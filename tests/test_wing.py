import base64
import json
import os
import socket
import sqlite3
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
import zipfile
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import mcp_server
from core import auth, conversations, paths, profiles, quota, router, state, tunnels, updater
from server import WingHandler, _WatcherMonitor, _WingHTTPServer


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
        self.assertTrue(updater.is_newer_version("v0.3.0", "0.2"))
        self.assertFalse(updater.is_newer_version("v0.2.0", "0.2"))

        def fake_gh(url, timeout=8):
            if url.endswith("/releases/latest"):
                return 200, {"tag_name": "v0.3.0", "html_url": "https://github.com/test/repo/releases/tag/v0.3.0", "published_at": "2026-12-10T00:00:00Z"}
            if "/commits?" in url:
                return 200, [{"sha": "abcdef1234567", "commit": {"committer": {"date": "2026-12-10T00:00:00Z"}, "message": "feat: update"}}]
            return 200, {"default_branch": "main", "stargazers_count": 42, "html_url": "https://github.com/test/repo"}

        state.update_state(lambda s: s["updater"].__setitem__("wing_repo", "test/repo"))
        state.update_state(lambda s: s["updater"].__setitem__("tracked_repos", ["saur8bh/multigravityide-pro"]))

        with mock.patch.object(updater, "_gh_get_json", side_effect=fake_gh) as m_gh:
            res1 = updater.check_all_versions(force=True)
            self.assertTrue(res1["update_available"])
            self.assertEqual(res1["wing_remote"]["latest_release"], "v0.3.0")
            calls_first = m_gh.call_count
            res2 = updater.check_all_versions(force=False)
            self.assertEqual(m_gh.call_count, calls_first)
            self.assertTrue(res2["update_available"])

        loc = updater.get_local_versions(use_cache=False)
        self.assertEqual(loc["wing_version"], "0.2.1")

        res_cached = updater.check_all_versions(cache_only=True)
        self.assertEqual(res_cached["wing_remote"]["latest_release"], "v0.3.0")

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

    def test_tunnel_parsers_and_sing_box_builder(self):
        t_http = tunnels.parse_tunnel_input("http://alice:sec@127.0.0.1:8888", name="ProxyHTTP")
        self.assertEqual(t_http["kind"], "http")
        self.assertEqual(t_http["port"], 8888)

        t_socks = tunnels.parse_tunnel_input("socks5h://127.0.0.1:1080", name="SocksLocal")
        self.assertEqual(t_socks["kind"], "socks5")

        vless_uri = "vless://11111111-1111-1111-1111-111111111111@v.example.com:443?security=reality&sni=cdn.example.com&pbk=PUBKEY123&sid=ab12&type=grpc&serviceName=tun#Germany"
        t_vless = tunnels.parse_tunnel_input(vless_uri)
        self.assertEqual(t_vless["kind"], "vless")
        self.assertEqual(t_vless["name"], "Germany")
        sb_vless = tunnels._build_sing_box_config(t_vless, 18080)
        self.assertEqual(sb_vless["inbounds"][0]["listen_port"], 18080)
        self.assertEqual(sb_vless["outbounds"][0]["tls"]["reality"]["public_key"], "PUBKEY123")
        self.assertEqual(sb_vless["outbounds"][0]["transport"]["type"], "grpc")

        vm_payload = base64.b64encode(json.dumps({
            "v": "2", "ps": "VMNode", "add": "vm.example.com", "port": "443",
            "id": "22222222-2222-2222-2222-222222222222", "net": "ws", "tls": "tls", "path": "/ws", "host": "vm.example.com",
        }).encode("utf-8")).decode("ascii")
        t_vmess = tunnels.parse_tunnel_input(f"vmess://{vm_payload}")
        self.assertEqual(t_vmess["kind"], "vmess")
        sb_vm = tunnels._build_sing_box_config(t_vmess, 18081)
        self.assertEqual(sb_vm["outbounds"][0]["transport"]["path"], "/ws")

        t_tr = tunnels.parse_tunnel_input("trojan://mypwd@tr.example.com:443?sni=tr.example.com#TrNode")
        self.assertEqual(t_tr["kind"], "trojan")
        sb_tr = tunnels._build_sing_box_config(t_tr, 18082)
        self.assertEqual(sb_tr["outbounds"][0]["password"], "mypwd")

        ss_cred = base64.b64encode(b"aes-256-gcm:sspass").decode("ascii").rstrip("=")
        t_ss = tunnels.parse_tunnel_input(f"ss://{ss_cred}@ss.example.com:8388#SSNode")
        self.assertEqual(t_ss["kind"], "shadowsocks")
        self.assertEqual(t_ss["method"], "aes-256-gcm")
        self.assertEqual(t_ss["password"], "sspass")

        wg_conf = (
            "[Interface]\nPrivateKey = PRIVKEY=\nAddress = 10.7.0.2/32\nMTU = 1280\n\n"
            "[Peer]\nPublicKey = PEERKEY=\nEndpoint = wg.example.com:51820\nReserved = 1, 2, 3\n"
        )
        t_wg = tunnels.parse_tunnel_input(wg_conf, name="WarpWG")
        self.assertEqual(t_wg["kind"], "wireguard")
        sb_wg = tunnels._build_sing_box_config(t_wg, 18083)
        self.assertEqual(sb_wg["outbounds"][0]["type"], "wireguard")
        self.assertEqual(sb_wg["outbounds"][0]["reserved"], [1, 2, 3])

        ovpn = "client\ndev tun\nproto udp\nremote vpn.example.com 1194\n"
        t_ov = tunnels.parse_tunnel_input(ovpn, name="CorpVPN")
        self.assertEqual(t_ov["kind"], "openvpn")

    def test_socks5_bridge_api_and_profile_tunnel_binding(self):
        class EchoHandler(BaseHTTPRequestHandler):
            def do_GET(self):
                body = b"hello-via-bridge"
                self.send_response(200)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            def log_message(self, *args):
                return

        target_srv = ThreadingHTTPServer(("127.0.0.1", 0), EchoHandler)
        target_port = target_srv.server_address[1]
        threading.Thread(target=target_srv.serve_forever, daemon=True).start()

        # Minimal local SOCKS5 server forwarding domain/IP CONNECT to loopback
        socks_srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        socks_srv.bind(("127.0.0.1", 0))
        socks_srv.listen(4)
        socks_port = socks_srv.getsockname()[1]
        stop_socks = threading.Event()

        def _serve_socks():
            socks_srv.settimeout(0.2)
            while not stop_socks.is_set():
                try:
                    c, _ = socks_srv.accept()
                except socket.timeout:
                    continue
                except OSError:
                    break
                def _handle(cli):
                    rem = None
                    try:
                        cli.recv(16)
                        cli.sendall(b"\x05\x00")
                        hdr = cli.recv(4)
                        atyp = hdr[3]
                        if atyp == 1:
                            host = socket.inet_ntoa(cli.recv(4))
                        elif atyp == 3:
                            ln = cli.recv(1)[0]
                            host = cli.recv(ln).decode("utf-8")
                        else:
                            cli.close()
                            return
                        port_b = cli.recv(2)
                        dport = int.from_bytes(port_b, "big")
                        rem = socket.create_connection((host, dport), timeout=3)
                        cli.sendall(b"\x05\x00\x00\x01\x00\x00\x00\x00\x00\x00")
                        def _pipe(a, b):
                            try:
                                while True:
                                    d = a.recv(4096)
                                    if not d:
                                        break
                                    b.sendall(d)
                            except OSError:
                                pass
                            finally:
                                try:
                                    b.shutdown(socket.SHUT_WR)
                                except OSError:
                                    pass
                        t1 = threading.Thread(target=_pipe, args=(cli, rem), daemon=True)
                        t2 = threading.Thread(target=_pipe, args=(rem, cli), daemon=True)
                        t1.start(); t2.start(); t1.join(timeout=2); t2.join(timeout=2)
                    except OSError:
                        pass
                    finally:
                        cli.close()
                        if rem is not None:
                            rem.close()
                threading.Thread(target=_handle, args=(c,), daemon=True).start()

        threading.Thread(target=_serve_socks, daemon=True).start()

        profiles.create_profile("tun-bound")
        profiles.create_profile("tun-direct")

        api_srv = ThreadingHTTPServer(("127.0.0.1", 0), WingHandler)
        api_port = api_srv.server_address[1]
        threading.Thread(target=api_srv.serve_forever, daemon=True).start()

        tid = None
        try:
            req_add = urllib.request.Request(
                f"http://127.0.0.1:{api_port}/api/tunnels",
                data=json.dumps({"raw": f"socks5h://127.0.0.1:{socks_port}", "name": "MockSocks"}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req_add, timeout=5) as r:
                added = json.loads(r.read().decode("utf-8"))
            self.assertTrue(added["ok"])
            tid = added["id"]

            # Set global default and verify Direct bypass vs bound profile
            req_def = urllib.request.Request(
                f"http://127.0.0.1:{api_port}/api/tunnels/default",
                data=json.dumps({"tunnel_id": tid}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req_def, timeout=5) as r:
                self.assertTrue(json.loads(r.read().decode("utf-8"))["ok"])

            req_meta = urllib.request.Request(
                f"http://127.0.0.1:{api_port}/api/profiles/tun-direct/meta",
                data=json.dumps({"tunnel_id": "__none__"}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="PATCH",
            )
            with urllib.request.urlopen(req_meta, timeout=5) as r:
                self.assertEqual(json.loads(r.read().decode("utf-8"))["meta"]["tunnel_id"], "__none__")

            env_bound = auth.build_profile_env("tun-bound")
            local_px = env_bound.get("HTTPS_PROXY")
            self.assertTrue(local_px and local_px.startswith("http://127.0.0.1:"))

            env_direct = auth.build_profile_env("tun-direct")
            self.assertNotIn("HTTPS_PROXY", env_direct)

            opener = urllib.request.build_opener(urllib.request.ProxyHandler({"http": local_px}))
            with opener.open(f"http://127.0.0.1:{target_port}/ping", timeout=5) as r:
                self.assertEqual(r.read(), b"hello-via-bridge")

            mcp_tunnels = mcp_server._handle_tool("list_tunnels_and_engines", {})
            self.assertTrue(any(t["id"] == tid and t["running"] for t in mcp_tunnels["tunnels"]))

            req_del = urllib.request.Request(
                f"http://127.0.0.1:{api_port}/api/tunnels/{tid}/delete",
                data=b"{}",
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req_del, timeout=5) as r:
                self.assertTrue(json.loads(r.read().decode("utf-8"))["ok"])
            tid = None
        finally:
            if tid:
                tunnels.stop_tunnel(tid)
            stop_socks.set()
            socks_srv.close()
            api_srv.shutdown()
            api_srv.server_close()
            target_srv.shutdown()
            target_srv.server_close()

    def test_tunnel_validation_legacy_ss_and_fail_closed(self):
        legacy_b64 = base64.b64encode(b"aes-256-gcm:secret-pass@198.51.100.77:8388").decode("ascii").rstrip("=")
        parsed_legacy = tunnels.parse_tunnel_input(f"ss://{legacy_b64}#LegacySS")
        self.assertEqual(parsed_legacy["server"], "198.51.100.77")
        self.assertEqual(parsed_legacy["port"], 8388)
        self.assertEqual(parsed_legacy["method"], "aes-256-gcm")
        self.assertEqual(parsed_legacy["password"], "secret-pass")

        for bad_uri in ("vless://bad", "trojan://nohost", "vmess://bm90anNvbg==", "ss://notbase64"):
            with self.assertRaises(ValueError):
                tunnels.parse_tunnel_input(bad_uri)

        profiles.create_profile("failclosed")
        state.update_state(lambda s: s["profiles_meta"].__setitem__("failclosed", {"tunnel_id": "nonexistent-tun"}))
        with self.assertRaises(FileNotFoundError):
            auth.build_profile_env("failclosed")

        ov = tunnels.add_tunnel("client\ndev tun\nproto udp\nremote vpn.example.com 1194\n", name="SysVPN")["tunnel"]
        with mock.patch.object(tunnels, "start_tunnel", return_value={"ok": True, "id": ov["id"], "local_proxy_url": None, "mode": "system-openvpn"}):
            tres = tunnels.test_tunnel(ov["id"])
        self.assertFalse(tres["ok"])
        listed = tunnels.list_tunnels()
        stored = next(t for t in listed["tunnels"] if t["id"] == ov["id"])
        self.assertIsNotNone(stored.get("last_test"))
        self.assertFalse(stored["last_test"]["ok"])

    def test_security_guards_and_default_process_matching(self):
        with self.assertRaises(ValueError):
            profiles.delete_template("../escape")

        # Zip Slip & manifest surface traversal guard in conversation zip import
        profiles.create_profile("zip-dst")
        bad_zip = Path(self.tmp.name) / "evil-convo.zip"
        cid = "aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee"
        with zipfile.ZipFile(bad_zip, "w") as zf:
            zf.writestr("manifest.json", json.dumps({"id": cid, "surface": "../../outside"}))
            zf.writestr(f"conversations/{cid}.pb", b"dummy")
            zf.writestr(f"brain/{cid}/../../escaped.txt", b"pwned")
        imp = conversations.import_conversation_zip(bad_zip, "zip-dst", fork_new_id=True)
        self.assertEqual(imp["surface"], "antigravity")
        self.assertFalse((self.base / "zip-dst" / "escaped.txt").exists())
        self.assertFalse((self.base / "zip-dst" / ".gemini" / "escaped.txt").exists())

        # Cross-origin POST block on local HTTP server
        srv = ThreadingHTTPServer(("127.0.0.1", 0), WingHandler)
        port = srv.server_address[1]
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            req = urllib.request.Request(
                f"http://127.0.0.1:{port}/api/profiles",
                data=json.dumps({"name": "evil-create"}).encode("utf-8"),
                headers={"Content-Type": "application/json", "Origin": "https://evil.example"},
                method="POST",
            )
            with self.assertRaises(urllib.error.HTTPError) as ctx:
                urllib.request.urlopen(req, timeout=5)
            self.assertEqual(ctx.exception.code, 403)
            ctx.exception.close()
        finally:
            srv.shutdown()
            srv.server_close()

        # Default process matching rejects child renderers / sidecars and honors Default user-data-dir
        self.assertIsNone(profiles._match_profile_process(
            {"Name": "Antigravity.exe", "ExecutablePath": "C:\\App\\Antigravity.exe", "CommandLine": "Antigravity.exe --import=file:///sidecar_sdk/register_loader.js"},
            str(self.real_home).lower(),
            True,
        ))
        def_app_dir = str(paths.get_default_user_data_dir("app"))
        self.assertEqual(profiles._match_profile_process(
            {"Name": "Antigravity.exe", "ExecutablePath": "C:\\App\\Antigravity.exe", "CommandLine": f'Antigravity.exe --type=utility --user-data-dir="{def_app_dir}"'},
            str(self.real_home).lower(),
            True,
        ), "app")

    def test_live_sync_sse_headers_and_watchers(self):
        import http.client

        profiles.create_profile("sse-prof")
        srv = _WingHTTPServer(("127.0.0.1", 0), WingHandler)
        port = srv.server_address[1]
        threading.Thread(target=srv.serve_forever, daemon=True).start()

        conn = None
        try:
            for ep in ("/", "/app.js", "/api/profiles", "/api/revision"):
                with urllib.request.urlopen(f"http://127.0.0.1:{port}{ep}", timeout=5) as r:
                    self.assertEqual(r.status, 200)
                    cc = r.headers.get("Cache-Control", "")
                    self.assertIn("no-store", cc)

            conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
            conn.request("GET", "/api/events")
            resp = conn.getresponse()
            self.assertEqual(resp.status, 200)
            self.assertIn("text/event-stream", resp.getheader("Content-Type", ""))

            def _read_sse_event():
                ev_name = None
                data_line = None
                while True:
                    line = resp.fp.readline().decode("utf-8").rstrip("\r\n")
                    if line == "":
                        if ev_name or data_line:
                            return ev_name, json.loads(data_line or "{}")
                        continue
                    if line.startswith(":"):
                        continue
                    if line.startswith("event: "):
                        ev_name = line[7:]
                    elif line.startswith("data: "):
                        data_line = line[6:]

            ev0, hello = _read_sse_event()
            self.assertEqual(ev0, "hello")
            self.assertIn("boot_id", hello)
            self.assertIn("ui_hash", hello)

            # Mutating state (like quota fetch) pushes an immediate SSE update
            state.update_state(lambda s: s["quota_cache"].__setitem__("sse-prof", {"status": "ok", "summary": {"five_hour_percent": 88.0}}))
            ev1, upd1 = _read_sse_event()
            self.assertEqual(ev1, "update")
            self.assertIn("profiles", upd1["scopes"])
            self.assertGreater(upd1["revision"], hello["revision"])

            # Disk watcher detects external profile creation (e.g. CLI wing new)
            mon = _WatcherMonitor()
            mon.poll_once(check_processes=False)
            profiles.create_profile("cli-created")
            changed = mon.poll_once(check_processes=False)
            self.assertIn("profiles", changed)
            ev2, upd2 = _read_sse_event()
            self.assertEqual(ev2, "update")
            self.assertIn("profiles", upd2["scopes"])

            # Browser OAuth login tracking fires completion & SSE login event
            fake_proc = mock.MagicMock()
            fake_proc.wait.return_value = 0
            with mock.patch.object(auth, "get_agy_binary", return_value="agy"), \
                 mock.patch.object(auth.subprocess, "Popen", return_value=fake_proc):
                lres = auth.start_cli_login("sse-prof", no_browser=False)
            self.assertTrue(lres["ok"])
            self.assertIn("session_id", lres)
            ev3, upd3 = _read_sse_event()
            self.assertEqual(ev3, "update")
            self.assertIn("login", upd3["scopes"])
            self.assertIn("profiles", upd3["scopes"])
            sess = auth.get_cli_login_session(lres["session_id"])
            self.assertIsNotNone(sess)
            self.assertTrue(sess["done"])
            self.assertTrue(sess["success"])
        finally:
            if conn is not None:
                conn.close()
            srv.shutdown()
            srv.server_close()

    def test_hardening_fixes_proxy_preflight_bindings_quota_and_stderr_drain(self):
        # 1. Profile name validation blocks traversal on destructive / export helpers
        for fn in (
            lambda: profiles.delete_profile(".."),
            lambda: profiles.export_profile_zip("..", Path(self.tmp.name) / "x.zip"),
            lambda: profiles.rename_profile("..", "safe-name"),
            lambda: profiles.save_template("..", "tpl"),
            lambda: profiles.sync_settings_from_default(".."),
            lambda: conversations.list_conversations(".."),
        ):
            with self.assertRaises(ValueError):
                fn()

        # 2. Trojan ws/fp + VMess truthy tls config builders
        t_tr = tunnels.parse_tunnel_input("trojan://pwd@tr.example.com:443?type=ws&path=/tj&host=cdn.tr.example.com&fp=chrome#TJ")
        sb_tr = tunnels._build_sing_box_config(t_tr, 18085)
        self.assertEqual(sb_tr["outbounds"][0]["transport"]["type"], "ws")
        self.assertEqual(sb_tr["outbounds"][0]["transport"]["path"], "/tj")
        self.assertEqual(sb_tr["outbounds"][0]["tls"]["utls"]["fingerprint"], "chrome")
        xr_tr = tunnels._build_xray_config(t_tr, 18086)
        self.assertEqual(xr_tr["outbounds"][0]["streamSettings"]["network"], "ws")
        self.assertEqual(xr_tr["outbounds"][0]["streamSettings"]["wsSettings"]["path"], "/tj")

        vm_bool = base64.b64encode(json.dumps({
            "v": "2", "ps": "VMBool", "add": "vm.example.com", "port": 443,
            "id": "33333333-3333-3333-3333-333333333333", "net": "grpc", "tls": "1", "serviceName": "vmg",
        }).encode("utf-8")).decode("ascii")
        t_vmb = tunnels.parse_tunnel_input(f"vmess://{vm_bool}")
        sb_vmb = tunnels._build_sing_box_config(t_vmb, 18087)
        self.assertTrue(sb_vmb["outbounds"][0]["tls"]["enabled"])
        self.assertEqual(sb_vmb["outbounds"][0]["transport"]["type"], "grpc")

        # 3. _launch_proxy_engine drains >100KB stderr without pipe deadlock
        noisy_script = Path(self.tmp.name) / "noisy_engine.py"
        noisy_script.write_text(
            "import sys, time\nsys.stderr.write(('ERR_LINE\\n' * 15000))\nsys.stderr.flush()\ntime.sleep(5)\n",
            encoding="utf-8",
        )
        orig_popen = tunnels.subprocess.Popen
        def _fake_engine_popen(cmd, **kwargs):
            return orig_popen([sys.executable, str(noisy_script)], **kwargs)
        try:
            with mock.patch.object(tunnels.subprocess, "Popen", side_effect=_fake_engine_popen):
                res = tunnels._launch_proxy_engine("drain-test", "sing-box", "sing-box", {"inbounds": []}, 18088)
            self.assertTrue(res["ok"])
            time.sleep(0.25)
            self.assertIsNone(tunnels._ACTIVE_PROCS["drain-test"]["proc"].poll())
        finally:
            tunnels.stop_tunnel("drain-test")

        # 4. Workspace binding matches regardless of trailing slash (and casing on Windows) when strategy=None
        profiles.create_profile("bound-prof")
        profiles.create_profile("other-prof")
        ws_path = str(Path(self.tmp.name) / "MyRepo")
        state.update_state(lambda s: s.__setitem__("workspace_bindings", {ws_path: "bound-prof"}))
        ws_probe = (ws_path.lower() if os.name == "nt" else ws_path) + os.sep
        picked = router.pick_next_profile(
            strategy=None,
            workspace=ws_probe,
            fallback_strategy="best-quota",
        )
        self.assertEqual(picked["profile"], "bound-prof")
        self.assertEqual(picked["reason"], "workspace-binding")

        # 4b. count_conversations & fast allow_stale profile listing avoid blocking on DB/process scans
        c_dir = self.base / "bound-prof" / ".gemini" / "antigravity" / "conversations"
        c_dir.mkdir(parents=True, exist_ok=True)
        (c_dir / "aaaa1111-1111-1111-1111-111111111111.pb").write_bytes(b"pb")
        (c_dir / "aaaa1111-1111-1111-1111-111111111111.db-wal").write_bytes(b"wal")
        self.assertEqual(conversations.count_conversations("bound-prof"), 1)
        fast_profs = profiles.list_profiles_detailed(allow_stale=True)
        bp = next(p for p in fast_profs if p["name"] == "bound-prof")
        self.assertEqual(bp["convo_count"], 1)

        # 5. check_network_preflight routes endpoint checks through HTTP proxy when provided
        seen_connects = []
        class ProxyHandler(BaseHTTPRequestHandler):
            def do_CONNECT(self):
                seen_connects.append(self.path)
                self.send_response(200, "Connection Established")
                self.end_headers()
            def do_GET(self):
                body = json.dumps({"ip": "203.0.113.5", "country_name": "Testland"}).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            def log_message(self, *args):
                return

        px_srv = ThreadingHTTPServer(("127.0.0.1", 0), ProxyHandler)
        px_port = px_srv.server_address[1]
        threading.Thread(target=px_srv.serve_forever, daemon=True).start()
        try:
            net = router.check_network_preflight(proxy_url=f"http://127.0.0.1:{px_port}", timeout=2.0)
            self.assertTrue(net["reachable"])
            self.assertIn("accounts.google.com:443", seen_connects)
            self.assertIn("oauth2.googleapis.com:443", seen_connects)
            self.assertIn("generativelanguage.googleapis.com:443", seen_connects)
            self.assertIn("ipapi.co:443", seen_connects)
            self.assertIn("api.ipify.org:443", seen_connects)
        finally:
            px_srv.shutdown()
            px_srv.server_close()

        # 6. Quota consecutive timeouts preserve cached data & keep health as stale (not needs_attention)
        profiles.create_profile("q-preserve")
        state.update_state(lambda s: s["quota_cache"].__setitem__("q-preserve", {
            "fetched_at": "2026-12-14T00:00:00Z",
            "status": "ok",
            "groups": [{"name": "Gemini", "buckets": [{"window": "5h", "remaining_percent": 77.0}]}],
            "pools": {"Gemini": {"five_hour_percent": 77.0}},
            "summary": {"five_hour_percent": 77.0},
        }))
        with mock.patch.object(quota, "get_agy_binary", return_value="agy"), \
             mock.patch.object(quota.subprocess, "run", side_effect=quota.subprocess.TimeoutExpired("agy", 30)):
            e1 = quota.fetch_profile_quota("q-preserve", timeout=1)
            e2 = quota.fetch_profile_quota("q-preserve", timeout=1)
        self.assertTrue(e1["stale_from_error"])
        self.assertTrue(e2["stale_from_error"])
        self.assertEqual(e2["summary"]["five_hour_percent"], 77.0)
        self.assertEqual(e2["last_ok_at"], "2026-12-14T00:00:00Z")
        self.assertEqual(profiles.classify_profile_health({"meta": {}, "quota": {**e2, "is_due": True}}), "stale")

        # 7. SQLite URI helper works with '#' in path
        hash_dir = Path(self.tmp.name) / "folder#1"
        hash_dir.mkdir(parents=True, exist_ok=True)
        hash_db = hash_dir / "chat#1.db"
        hc = sqlite3.connect(str(hash_db))
        hc.execute("CREATE TABLE meta (title TEXT)")
        hc.execute("INSERT INTO meta VALUES ('Hash Title')")
        hc.commit()
        hc.close()
        self.assertEqual(conversations._extract_summary_from_db(hash_db)[0], "Hash Title")

        # 8. Server IPv6 Host validation allows [::1] and rejects malformed/remote bracket hosts
        import http.client
        api_srv = _WingHTTPServer(("127.0.0.1", 0), WingHandler)
        api_port = api_srv.server_address[1]
        threading.Thread(target=api_srv.serve_forever, daemon=True).start()
        try:
            c1 = http.client.HTTPConnection("127.0.0.1", api_port, timeout=5)
            c1.request("PATCH", "/api/settings", body="{}", headers={"Host": f"[::1]:{api_port}", "Content-Type": "application/json"})
            r1 = c1.getresponse()
            self.assertEqual(r1.status, 200)
            c1.close()

            c2 = http.client.HTTPConnection("127.0.0.1", api_port, timeout=5)
            c2.request("PATCH", "/api/settings", body="{}", headers={"Host": f"[evil.example]:{api_port}", "Content-Type": "application/json"})
            r2 = c2.getresponse()
            self.assertEqual(r2.status, 403)
            c2.close()
        finally:
            api_srv.shutdown()
            api_srv.server_close()

    def test_background_quota_safeguards_and_pacing(self):
        # Default polling interval is 15 minutes
        self.assertEqual(state.load_state()["routing_policy"]["auto_refresh_minutes"], 15)

        profiles.create_profile("p-disabled")
        profiles.create_profile("p-empty")
        profiles.create_profile("p-unsigned-cached")
        profiles.create_profile("p-signed-a")
        profiles.create_profile("p-signed-b")

        # Give p-signed-a an email token file and p-signed-b a standalone token file
        tok_a = self.base / "p-signed-a" / ".gemini" / auth.TOKEN_FILENAMES[0]
        tok_a.parent.mkdir(parents=True, exist_ok=True)
        tok_a.write_text(json.dumps({"email": "a@example.com"}), encoding="utf-8")

        tok_b = self.base / "p-signed-b" / ".gemini" / auth.TOKEN_FILENAMES[1]
        tok_b.parent.mkdir(parents=True, exist_ok=True)
        tok_b.write_text("opaque-token", encoding="utf-8")

        state.update_state(lambda s: (
            s["profiles_meta"].update({"p-disabled": {"enabled_in_rotation": False}}),
            s["quota_cache"].update({
                "p-unsigned-cached": {
                    "fetched_at": state.utc_now_iso(),
                    "status": "not_signed_in",
                    "groups": [],
                    "pools": {},
                    "summary": {},
                }
            }),
        ))

        # Manual/default check still reports uncached or error entries due
        self.assertTrue(quota.is_quota_due("p-disabled"))
        self.assertTrue(quota.is_quota_due("p-empty"))
        self.assertTrue(quota.is_quota_due("p-unsigned-cached"))

        # Background safeguards skip disabled, empty unauthenticated, and not_signed_in profiles
        self.assertFalse(quota.is_quota_due("p-disabled", skip_disabled=True, skip_unsigned=True))
        self.assertFalse(quota.is_quota_due("p-empty", skip_disabled=True, skip_unsigned=True))
        self.assertFalse(quota.is_quota_due("p-unsigned-cached", skip_disabled=True, skip_unsigned=True))
        self.assertTrue(quota.is_quota_due("p-signed-a", skip_disabled=True, skip_unsigned=True))
        self.assertTrue(quota.is_quota_due("p-signed-b", skip_disabled=True, skip_unsigned=True))

        fetched = []
        sleeps = []

        def fake_fetch(name: str):
            fetched.append(name)
            return {"status": "ok", "groups": [], "pools": {}, "summary": {}}

        with mock.patch.object(quota, "fetch_profile_quota", side_effect=fake_fetch), \
             mock.patch.object(quota.time, "sleep", side_effect=lambda s: sleeps.append(s)):
            res = quota.refresh_due_quotas(
                ["p-disabled", "p-empty", "p-unsigned-cached", "p-signed-a", "p-signed-b"],
                max_workers=1,
                skip_disabled=True,
                skip_unsigned=True,
                stagger_seconds=0.5,
            )

        self.assertEqual(res["refreshed_profiles"], ["p-signed-a", "p-signed-b"])
        self.assertEqual(fetched, ["p-signed-a", "p-signed-b"])
        self.assertEqual(sleeps, [0.5])


if __name__ == "__main__":
    unittest.main()
