import json
import os
import sqlite3
import sys
import tempfile
import threading
import unittest
import urllib.request
from datetime import datetime, timedelta, timezone
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import mcp_server
from core import auth, conversations, paths, profiles, quota, router, state, updater
from server import WingHandler


class AntigravityWingTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name) / "AntigravityProfiles"
        self.wing_dir = Path(self.tmp.name) / ".antigravity-wing"
        self.real_home = Path(self.tmp.name) / "RealHome"
        self.real_home.mkdir(parents=True, exist_ok=True)
        self.env_patch = mock.patch.dict(os.environ, {
            "ANTIGRAVITY_WING_HOME": str(self.base),
            "ANTIGRAVITY_WING_DIR": str(self.wing_dir),
            "ANTIGRAVITY_WING_REAL_HOME": str(self.real_home),
        })
        self.env_patch.start()

    def tearDown(self):
        self.env_patch.stop()
        self.tmp.cleanup()

    def test_profile_lifecycle_rename_soft_delete_restore_and_zip(self):
        profiles.create_profile("alpha")
        tok = self.base / "alpha" / ".gemini" / "jetski-standalone-oauth-token-unified"
        tok.write_text(json.dumps({"id_token_email": "alpha@example.com"}), encoding="utf-8")
        self.assertEqual(auth.get_profile_email("alpha"), "alpha@example.com")

        zip_out = Path(self.tmp.name) / "alpha.zip"
        profiles.export_profile_zip("alpha", zip_out)
        self.assertTrue(zip_out.exists())
        imp = profiles.import_profile_zip(zip_out, custom_name="alpha-copy")
        self.assertEqual(imp["imported_as"], "alpha-copy")
        self.assertEqual(auth.get_profile_email("alpha-copy"), "alpha@example.com")

        state.update_state(lambda s: s["profiles_meta"].__setitem__("alpha", {"group": "Work", "proxy_url": "http://127.0.0.1:7890"}))
        profiles.rename_profile("alpha", "alpha-v2")
        self.assertFalse((self.base / "alpha").exists())
        self.assertTrue((self.base / "alpha-v2").exists())
        st = state.load_state()
        self.assertIn("alpha-v2", st["profiles_meta"])
        self.assertEqual(auth.build_profile_env("alpha-v2").get("HTTPS_PROXY"), "http://127.0.0.1:7890")

        dres = profiles.delete_profile("alpha-v2", force_unlock=False, soft_delete=True)
        self.assertTrue(dres["ok"])
        rec = profiles.list_recovery_profiles()
        self.assertEqual(len(rec), 1)
        profiles.restore_recovery_profile(rec[0]["folder"], new_name="alpha-restored")
        self.assertTrue((self.base / "alpha-restored").exists())

    def test_multi_pool_quota_weekly_disqualification_and_due(self):
        profiles.create_profile("p-weekly-dead")
        profiles.create_profile("p-healthy")

        now_iso = state.utc_now_iso()
        future_iso = (datetime.now(timezone.utc) + timedelta(hours=3)).strftime("%Y-%m-%dT%H:%M:%SZ")
        past_iso = (datetime.now(timezone.utc) - timedelta(minutes=5)).strftime("%Y-%m-%dT%H:%M:%SZ")

        def seed(s):
            s["profiles_meta"]["Default"] = {"enabled_in_rotation": False}
            s["quota_cache"]["p-weekly-dead"] = {
                "fetched_at": now_iso,
                "status": "ok",
                "summary": {"five_hour_percent": 95.0, "weekly_percent": 2.0, "five_hour_reset": future_iso},
                "pools": {"Gemini Models": {"five_hour_percent": 95.0, "weekly_percent": 2.0}},
            }
            s["quota_cache"]["p-healthy"] = {
                "fetched_at": now_iso,
                "status": "ok",
                "summary": {"five_hour_percent": 60.0, "weekly_percent": 80.0, "five_hour_reset": past_iso},
                "pools": {
                    "Gemini Models": {"five_hour_percent": 60.0, "weekly_percent": 80.0},
                    "Claude & GPT": {"five_hour_percent": 75.0, "weekly_percent": 90.0},
                },
            }
        state.update_state(seed)

        picked = router.pick_next_profile(strategy="best-quota")
        self.assertEqual(picked["profile"], "p-healthy")
        self.assertTrue(quota.is_quota_due("p-healthy"))
        self.assertFalse(quota.is_quota_due("p-weekly-dead"))

        recs = router.get_recommendations()
        self.assertEqual(recs["best_overall"], "p-healthy")
        self.assertEqual(recs["best_claude"], "p-healthy")

    def test_conversations_preview_export_import_orphans_analytics(self):
        profiles.create_profile("src-prof")
        profiles.create_profile("dst-prof")
        cid = "11111111-2222-3333-4444-555555555555"
        cli_conv = self.base / "src-prof" / ".gemini" / "antigravity-cli" / "conversations"
        cli_brain = self.base / "src-prof" / ".gemini" / "antigravity-cli" / "brain" / cid
        cli_conv.mkdir(parents=True, exist_ok=True)
        cli_brain.mkdir(parents=True, exist_ok=True)
        (cli_brain / "task.md").write_text("# Test CLI Task\n- Step 1\n", encoding="utf-8")
        (cli_brain / "transcript.jsonl").write_text(json.dumps({"role": "user", "text": "Hello agent"}) + "\n", encoding="utf-8")

        db_path = cli_conv / f"{cid}.db"
        conn = sqlite3.connect(str(db_path))
        conn.execute("CREATE TABLE meta (title TEXT)")
        conn.execute("INSERT INTO meta VALUES ('Test CLI Task')")
        conn.commit()
        conn.close()

        sum_db = self.base / "src-prof" / ".gemini" / "antigravity-cli" / "conversation_summaries.db"
        sc = sqlite3.connect(str(sum_db))
        sc.execute("CREATE TABLE summaries (conversation_id TEXT)")
        sc.execute("INSERT INTO summaries VALUES ('other-id')")
        sc.commit()
        sc.close()

        orphans = conversations.check_orphaned_conversations(["src-prof"])
        self.assertEqual(len(orphans), 1)
        self.assertEqual(orphans[0]["id"], cid)

        prev = conversations.get_conversation_preview("src-prof", cid)
        self.assertIn("task.md", prev["artifacts"])
        self.assertEqual(prev["transcript_turns"][0]["text"], "Hello agent")

        czip = Path(self.tmp.name) / "chat.zip"
        conversations.export_conversation_zip("src-prof", cid, czip)
        imp = conversations.import_conversation_zip(czip, "dst-prof", fork_new_id=True)
        self.assertNotEqual(imp["target_id"], cid)
        self.assertEqual(len(conversations.list_conversations("dst-prof")), 1)

        analytics = conversations.get_usage_analytics(["src-prof", "dst-prof"])
        self.assertEqual(analytics["total_conversations"], 2)

    def test_mcp_and_http_server_endpoints(self):
        profiles.create_profile("web1")
        mcp_res = mcp_server._handle_tool("list_profiles_and_quotas", {})
        self.assertTrue(any(p["name"] == "web1" for p in mcp_res["profiles"]))

        httpd = ThreadingHTTPServer(("127.0.0.1", 0), WingHandler)
        port = httpd.server_address[1]
        t = threading.Thread(target=httpd.serve_forever, daemon=True)
        t.start()
        try:
            for endpoint in ("/api/profiles", "/api/doctor", "/api/storage-stats", "/api/analytics", "/api/recovery"):
                with urllib.request.urlopen(f"http://127.0.0.1:{port}{endpoint}", timeout=5) as r:
                    self.assertEqual(r.status, 200)
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=5) as r:
                html = r.read().decode("utf-8")
                self.assertIn("Antigravity Wing", html)
                self.assertIn("btn-open-donate", html)
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/donate", timeout=5) as r:
                donate = json.loads(r.read().decode("utf-8"))
                self.assertEqual(donate["bank_card"]["number"], "6219861903885910")
        finally:
            httpd.shutdown()
            httpd.server_close()

    def test_github_version_checker_and_cache(self):
        self.assertTrue(updater.is_newer_version("v0.2.0", "0.1"))
        self.assertFalse(updater.is_newer_version("v0.1.0", "0.1"))

        def fake_gh(url, timeout=8):
            if url.endswith("/releases/latest"):
                return 200, {"tag_name": "v0.2.0", "html_url": "https://github.com/test/repo/releases/tag/v0.2.0", "published_at": "2026-12-10T00:00:00Z"}
            if "/commits?" in url:
                return 200, [{"sha": "abcdef1234567", "commit": {"committer": {"date": "2026-12-10T00:00:00Z"}, "message": "feat: update"}}]
            return 200, {"default_branch": "main", "stargazers_count": 42, "html_url": "https://github.com/test/repo"}

        state.update_state(lambda s: s["updater"].__setitem__("wing_repo", "test/repo"))
        state.update_state(lambda s: s["updater"].__setitem__("tracked_repos", ["saur8bh/multigravityide-pro"]))

        with mock.patch.object(updater, "_gh_get_json", side_effect=fake_gh) as m_gh:
            res1 = updater.check_all_versions(force=True)
            self.assertTrue(res1["update_available"])
            self.assertEqual(res1["wing_remote"]["latest_release"], "v0.2.0")
            calls_first = m_gh.call_count
            res2 = updater.check_all_versions(force=False)
            self.assertEqual(m_gh.call_count, calls_first)
            self.assertTrue(res2["update_available"])

        loc = updater.get_local_versions()
        self.assertEqual(loc["wing_version"], "0.1")

        res_cached = updater.check_all_versions(cache_only=True)
        self.assertEqual(res_cached["wing_remote"]["latest_release"], "v0.2.0")

        inst = profiles.install_extension_and_mcp(install_ext=True, register_mcp=True)
        self.assertTrue(any(p.endswith(os.path.join(".gemini", "config", "mcp_config.json")) for p in inst["registered_mcp_configs"]))

    def test_cross_platform_macos_and_linux_layouts(self):
        with mock.patch.dict(os.environ, {"ANTIGRAVITY_WING_PLATFORM": "linux"}):
            self.assertEqual(paths.get_platform(), "linux")
            profiles.create_profile("lin-dev", make_shortcut=True)
            pdir = self.base / "lin-dev"
            self.assertTrue((pdir / ".config" / "Antigravity IDE" / "User").exists())
            self.assertTrue((pdir / ".local" / "share").exists())
            env = auth.build_profile_env("lin-dev")
            self.assertEqual(env["XDG_CONFIG_HOME"], str(pdir / ".config"))
            self.assertEqual(env["WSL_INTEROP"], "1")
            desktop = self.real_home / ".local" / "share" / "applications" / "antigravity-wing-lin-dev.desktop"
            self.assertTrue(desktop.exists())
            self.assertEqual(profiles._parse_file_uri_to_path("file:///home/user/My%20App"), "/home/user/My App")
            self.assertIn("complete -W", profiles.get_completion_script("bash"))

        with mock.patch.dict(os.environ, {"ANTIGRAVITY_WING_PLATFORM": "darwin"}):
            self.assertEqual(paths.get_platform(), "darwin")
            profiles.create_profile("mac-dev", make_shortcut=True)
            pdir = self.base / "mac-dev"
            self.assertTrue((pdir / "Library" / "Application Support" / "Antigravity IDE" / "User").exists())
            app_bundle = self.real_home / "Applications" / "Antigravity Wing - mac-dev.app"
            self.assertTrue((app_bundle / "Contents" / "Info.plist").exists())
            self.assertTrue((app_bundle / "Contents" / "MacOS" / "run").exists())
            self.assertIn("compdef", profiles.get_completion_script("zsh"))


if __name__ == "__main__":
    unittest.main()
