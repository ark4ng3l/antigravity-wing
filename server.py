"""Local HTTP + JSON API server, background quota scheduler, and static Web UI host."""

from __future__ import annotations

import json
import mimetypes
import os
import re
import subprocess
import tempfile
import threading
import time
import urllib.parse
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, Optional

from core.auth import check_cli_auth_status, get_cli_login_session, start_cli_login, submit_cli_login_code
from core.conversations import (
    check_orphaned_conversations,
    copy_conversation,
    delete_conversation,
    export_conversation_zip,
    get_conversation_preview,
    get_usage_analytics,
    import_conversation_zip,
    search_conversations_globally,
)
from core.paths import discover_products, get_base_dir, get_platform, get_real_home, get_wing_data_dir
from core.profiles import (
    clone_profile,
    create_profile,
    create_windows_shortcut,
    delete_profile,
    delete_template,
    export_profile_zip,
    get_completion_script,
    get_storage_stats,
    import_profile_zip,
    install_extension_and_mcp,
    launch_profile,
    list_profile_names,
    list_profiles_detailed,
    list_recent_workspaces,
    list_recovery_profiles,
    list_templates,
    rename_profile,
    restore_recovery_profile,
    run_doctor,
    save_template,
    sync_settings_from_default,
)
from core.quota import fetch_profile_quota, refresh_all_quotas, refresh_due_quotas
from core.router import check_network_preflight, get_recommendations, switch_profile
from core.state import load_state, update_state
from core.tunnels import (
    add_tunnel,
    delete_tunnel,
    list_tunnels,
    set_default_tunnel,
    start_tunnel,
    stop_all_tunnels,
    stop_tunnel,
    test_tunnel,
)
from core.updater import apply_git_update, check_all_versions, check_github_repo, get_local_versions

ROOT_DIR = Path(__file__).resolve().parent
UI_DIR = ROOT_DIR / "ui"
_NOTIFIED_LOW: set[str] = set()


def _send_windows_toast(title: str, body: str) -> None:
    plat = get_platform()
    if plat == "windows" and os.name == "nt":
        safe_t = title.replace("'", " ")
        safe_b = body.replace("'", " ")
        ps = (
            "Add-Type -AssemblyName System.Windows.Forms; "
            "$n = New-Object System.Windows.Forms.NotifyIcon; "
            "$n.Icon = [System.Drawing.SystemIcons]::Information; "
            "$n.Visible = $true; "
            f"$n.ShowBalloonTip(5000, '{safe_t}', '{safe_b}', [System.Windows.Forms.ToolTipIcon]::Warning); "
            "Start-Sleep -Seconds 5; $n.Dispose()"
        )
        try:
            subprocess.Popen(
                ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps],
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
        except Exception:
            pass
    elif plat == "darwin":
        try:
            t_esc = title.replace('"', '\\"')
            b_esc = body.replace('"', '\\"')
            subprocess.Popen(["osascript", "-e", f'display notification "{b_esc}" with title "{t_esc}"'])
        except Exception:
            pass
    else:
        import shutil
        if shutil.which("notify-send"):
            try:
                subprocess.Popen(["notify-send", title, body])
            except Exception:
                pass


def _background_scheduler_loop(stop_event: threading.Event) -> None:
    """Periodically refresh due profile quotas and alert when active accounts drop low."""
    while not stop_event.wait(60):
        try:
            st = load_state()
            pol = st.get("routing_policy") or {}
            interval_min = max(1, int(pol.get("auto_refresh_minutes", 10)))
            threshold = float(pol.get("threshold_percent", 5.0))
            notify = bool(pol.get("notify_low_quota", True))

            # Use max_cache_age or interval_min to refresh due profiles
            names = list_profile_names(include_default=True)
            res = refresh_due_quotas(names)
            for pname, q in (res.get("results") or {}).items():
                sm = q.get("summary") or {}
                h5 = sm.get("five_hour_percent")
                if notify and h5 is not None and h5 <= threshold and pname not in _NOTIFIED_LOW:
                    _NOTIFIED_LOW.add(pname)
                    _send_windows_toast(
                        "Antigravity Wing — Low Quota",
                        f"Profile '{pname}' 5h quota is at {h5}%. Consider switching accounts.",
                    )
                elif h5 is not None and h5 > threshold:
                    _NOTIFIED_LOW.discard(pname)

            # Sleep remaining minutes
            for _ in range(max(0, interval_min - 1)):
                if stop_event.wait(60):
                    return
        except Exception:
            pass


class WingHandler(BaseHTTPRequestHandler):
    server_version = "AntigravityWing/0.1"

    def log_message(self, format: str, *args: Any) -> None:
        return

    def _allowed_origin(self) -> Optional[str]:
        origin = (self.headers.get("Origin") or "").strip()
        if origin and re.match(r"^https?://(127\.0\.0\.1|localhost|\[::1\])(:\d+)?$", origin, re.IGNORECASE):
            return origin
        return None

    def _is_local_request(self) -> bool:
        host = (self.headers.get("Host") or "").split(":", 1)[0].strip("[]").lower()
        if host and host not in ("127.0.0.1", "localhost", "::1"):
            return False
        origin = (self.headers.get("Origin") or "").strip()
        if origin and not self._allowed_origin():
            return False
        return True

    def _send_cors_headers(self) -> None:
        origin = self._allowed_origin()
        if origin:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Vary", "Origin")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PATCH, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def _send_json(self, data: Any, status: int = 200) -> None:
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self._send_cors_headers()
        self.end_headers()
        self.wfile.write(body)

    def _send_file_download(self, file_path: Path, download_name: str) -> None:
        data = file_path.read_bytes()
        safe_name = re.sub(r"[^A-Za-z0-9._-]", "_", download_name)
        self.send_response(200)
        self.send_header("Content-Type", "application/zip")
        self.send_header("Content-Disposition", f'attachment; filename="{safe_name}"')
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _read_json(self) -> Dict[str, Any]:
        ln = int(self.headers.get("Content-Length") or 0)
        if ln <= 0:
            return {}
        raw = self.rfile.read(ln)
        return json.loads(raw.decode("utf-8"))

    def do_OPTIONS(self) -> None:
        self.send_response(HTTPStatus.NO_CONTENT)
        self._send_cors_headers()
        self.end_headers()

    def _serve_static(self, rel_path: str) -> None:
        clean = rel_path.lstrip("/") or "index.html"
        target = (UI_DIR / clean).resolve()
        if not str(target).startswith(str(UI_DIR.resolve())) or not target.exists() or not target.is_file():
            target = UI_DIR / "index.html"
        if not target.exists():
            self._send_json({"error": "UI not found"}, status=404)
            return
        ctype, _ = mimetypes.guess_type(str(target))
        data = target.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", f"{ctype or 'application/octet-stream'}; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        qs = urllib.parse.parse_qs(parsed.query)

        try:
            if path == "/api/health":
                check_net = qs.get("network", ["0"])[0] == "1"
                proxy_url = qs.get("proxy", [None])[0]
                return self._send_json({
                    "ok": True,
                    "real_home": str(get_real_home()),
                    "base_dir": str(get_base_dir()),
                    "products": discover_products(),
                    "network": check_network_preflight(proxy_url=proxy_url) if check_net else None,
                })

            if path == "/api/profiles":
                include_sizes = qs.get("sizes", ["0"])[0] == "1"
                state = load_state()
                return self._send_json({
                    "profiles": list_profiles_detailed(include_sizes=include_sizes),
                    "recommendations": get_recommendations(),
                    "strategy": state.get("strategy", "best-quota"),
                    "default_target": state.get("default_target", "auto"),
                    "last_active_profile": state.get("last_active_profile"),
                    "routing_policy": state.get("routing_policy"),
                    "ui_prefs": state.get("ui_prefs"),
                    "products": discover_products(),
                    "default_tunnel_id": state.get("default_tunnel_id"),
                    "tunnels": list_tunnels().get("tunnels", []),
                })

            if path == "/api/state":
                return self._send_json(load_state())

            if path == "/api/recommendations":
                return self._send_json(get_recommendations())

            if path == "/api/templates":
                return self._send_json({"templates": list_templates()})

            if path == "/api/recovery":
                return self._send_json({"items": list_recovery_profiles()})

            if path == "/api/recent-workspaces":
                return self._send_json({"workspaces": list_recent_workspaces()})

            if path == "/api/storage-stats":
                return self._send_json(get_storage_stats())

            if path == "/api/doctor":
                return self._send_json(run_doctor())

            if path == "/api/tunnels":
                return self._send_json(list_tunnels())

            if path == "/api/donate":
                df = ROOT_DIR / "donate.json"
                if df.exists():
                    return self._send_json(json.loads(df.read_text(encoding="utf-8")))
                return self._send_json({"enabled": False})

            if path == "/api/version-check":
                force = qs.get("force", ["0"])[0] == "1"
                cache_only = qs.get("cache_only", ["0"])[0] == "1"
                repo = qs.get("repo", [None])[0]
                if repo:
                    return self._send_json(check_github_repo(repo))
                if qs.get("local_only", ["0"])[0] == "1":
                    return self._send_json({"ok": True, "local": get_local_versions()})
                return self._send_json(check_all_versions(force=force, cache_only=cache_only))

            if path == "/api/completion":
                sh = qs.get("shell", [None])[0]
                return self._send_json({"ok": True, "script": get_completion_script(sh)})

            if path == "/api/convos":
                q = qs.get("q", [""])[0]
                prof = qs.get("profile", [""])[0]
                names = [prof] if prof else list_profile_names(include_default=True)
                return self._send_json({"conversations": search_conversations_globally(names, query=q)})

            if path == "/api/convos/preview":
                prof = qs.get("profile", [""])[0]
                cid = qs.get("id", [""])[0]
                return self._send_json(get_conversation_preview(prof, cid))

            if path == "/api/convos/orphans":
                names = list_profile_names(include_default=True)
                return self._send_json({"orphans": check_orphaned_conversations(names)})

            if path == "/api/analytics":
                names = list_profile_names(include_default=True)
                return self._send_json(get_usage_analytics(names))

            if path == "/api/convos/export":
                prof = qs.get("profile", [""])[0]
                cid = qs.get("id", [""])[0]
                with tempfile.TemporaryDirectory() as td:
                    zpath = Path(td) / f"{cid[:12]}.zip"
                    export_conversation_zip(prof, cid, zpath)
                    return self._send_file_download(zpath, f"convo-{prof}-{cid[:8]}.zip")

            parts = [p for p in path.split("/") if p]
            if len(parts) == 4 and parts[0] == "api" and parts[1] == "profiles" and parts[3] == "export":
                pname = urllib.parse.unquote(parts[2])
                with tempfile.TemporaryDirectory() as td:
                    zpath = Path(td) / f"{pname}.zip"
                    export_profile_zip(pname, zpath)
                    return self._send_file_download(zpath, f"profile-{pname}.zip")

            if path.startswith("/api/login/session/"):
                sid = path.split("/")[-1]
                sess = get_cli_login_session(sid)
                if not sess:
                    return self._send_json({"error": "Not found"}, status=404)
                return self._send_json(sess)

            if not path.startswith("/api/"):
                return self._serve_static(path)

            self._send_json({"error": "Endpoint not found"}, status=404)
        except Exception as exc:
            self._send_json({"ok": False, "error": str(exc)}, status=500)

    def do_POST(self) -> None:
        if not self._is_local_request():
            return self._send_json({"ok": False, "error": "Forbidden cross-origin request"}, status=403)
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        try:
            body = self._read_json()

            if path == "/api/profiles":
                res = create_profile(
                    name=body.get("name", ""),
                    auth_only=bool(body.get("auth_only", False)),
                    from_template=body.get("from_template") or None,
                    make_shortcut=bool(body.get("make_shortcut", False)),
                )
                return self._send_json(res, status=201)

            if path == "/api/profiles/import":
                res = import_profile_zip(Path(body["archive_path"]), custom_name=body.get("custom_name") or None)
                return self._send_json(res, status=201)

            if path == "/api/recovery/restore":
                res = restore_recovery_profile(body["folder"], new_name=body.get("new_name") or None)
                return self._send_json(res)

            if path == "/api/switch":
                res = switch_profile(
                    target_profile=body.get("target_profile") or None,
                    strategy=body.get("strategy") or None,
                    target_app=body.get("target_app", "auto"),
                    workspace=body.get("workspace") or None,
                    carry_last_convo=bool(body.get("carry_last_convo", False)),
                    source_profile=body.get("source_profile") or None,
                    close_source=body.get("close_source"),
                )
                return self._send_json(res)

            if path == "/api/quota/refresh-all":
                names = list_profile_names(include_default=True)
                res = refresh_all_quotas(names)
                return self._send_json({"ok": True, "quotas": res})

            if path == "/api/quota/refresh-due":
                names = list_profile_names(include_default=True)
                res = refresh_due_quotas(names)
                return self._send_json({"ok": True, **res})

            if path == "/api/convos/copy":
                res = copy_conversation(
                    src_profile=body["source_profile"],
                    convo_id=body["convo_id"],
                    dest_profile=body["dest_profile"],
                    fork_new_id=bool(body.get("fork", False)),
                )
                return self._send_json(res)

            if path == "/api/convos/import":
                res = import_conversation_zip(
                    Path(body["archive_path"]),
                    dest_profile=body["dest_profile"],
                    fork_new_id=bool(body.get("fork", False)),
                )
                return self._send_json(res)

            if path == "/api/convos/delete":
                ok = delete_conversation(body["profile"], body["convo_id"])
                return self._send_json({"ok": ok})

            if path == "/api/templates":
                res = save_template(body["profile"], body["template_name"])
                return self._send_json(res)

            if path == "/api/templates/delete":
                res = delete_template(body["template_name"])
                return self._send_json(res)

            if path == "/api/integrations/install":
                res = install_extension_and_mcp(
                    install_ext=bool(body.get("install_ext", True)),
                    register_mcp=bool(body.get("register_mcp", True)),
                )
                return self._send_json(res)

            if path == "/api/version-check/repos":
                def _upd_repos(s: Dict[str, Any]) -> None:
                    u = s.setdefault("updater", {})
                    if "wing_repo" in body:
                        u["wing_repo"] = str(body["wing_repo"] or "").strip()
                    elif "studio_repo" in body:
                        u["wing_repo"] = str(body["studio_repo"] or "").strip()
                    if "tracked_repos" in body and isinstance(body["tracked_repos"], list):
                        u["tracked_repos"] = [str(r).strip() for r in body["tracked_repos"] if str(r).strip()]
                st = update_state(_upd_repos)
                return self._send_json({"ok": True, "updater": st.get("updater")})

            if path == "/api/version-check/update":
                return self._send_json(apply_git_update())

            if path == "/api/tunnels":
                raw_input = body.get("raw") or body.get("uri") or body.get("config") or ""
                res = add_tunnel(raw_input, name=body.get("name"))
                return self._send_json(res, status=200 if res.get("ok") else 400)

            if path == "/api/tunnels/default":
                return self._send_json(set_default_tunnel(body.get("tunnel_id")))

            if path.startswith("/api/login/session/") and path.endswith("/code"):
                sid = path.split("/")[-2]
                res = submit_cli_login_code(sid, body.get("code", ""))
                return self._send_json(res)

            parts = [p for p in path.split("/") if p]
            if len(parts) == 4 and parts[0] == "api" and parts[1] == "tunnels":
                tid = urllib.parse.unquote(parts[2])
                action = parts[3]
                if action == "start":
                    res = start_tunnel(tid)
                    return self._send_json(res, status=200 if res.get("ok") else 400)
                if action == "stop":
                    return self._send_json(stop_tunnel(tid))
                if action == "test":
                    return self._send_json(test_tunnel(tid))
                if action == "delete":
                    res = delete_tunnel(tid)
                    return self._send_json(res, status=200 if res.get("ok") else 404)

            if len(parts) == 4 and parts[0] == "api" and parts[1] == "profiles":
                name = urllib.parse.unquote(parts[2])
                action = parts[3]

                if action == "launch":
                    res = launch_profile(
                        name,
                        target=body.get("target", "auto"),
                        workspace=body.get("workspace") or None,
                    )
                    update_state(lambda s: s.__setitem__("last_active_profile", name))
                    return self._send_json(res)

                if action == "quota":
                    res = fetch_profile_quota(name)
                    return self._send_json({"ok": True, "profile": name, "quota": res})

                if action == "login":
                    res = start_cli_login(name, no_browser=bool(body.get("no_browser", False)))
                    return self._send_json(res)

                if action == "login-status":
                    return self._send_json(check_cli_auth_status(name))

                if action == "sync-settings":
                    return self._send_json(sync_settings_from_default(name, include_skills=bool(body.get("include_skills", True))))

                if action == "clone":
                    return self._send_json(clone_profile(name, body["dest_name"]))

                if action == "rename":
                    return self._send_json(rename_profile(name, body["new_name"], force_unlock=bool(body.get("force_unlock", True))))

                if action == "shortcut":
                    sc = create_windows_shortcut(name)
                    return self._send_json({"ok": bool(sc), "shortcut": sc})

                if action == "delete":
                    return self._send_json(delete_profile(
                        name,
                        force_unlock=bool(body.get("force_unlock", True)),
                        soft_delete=bool(body.get("soft_delete", True)),
                    ))

            self._send_json({"error": "Endpoint not found"}, status=404)
        except Exception as exc:
            self._send_json({"ok": False, "error": str(exc)}, status=400)

    def do_PATCH(self) -> None:
        if not self._is_local_request():
            return self._send_json({"ok": False, "error": "Forbidden cross-origin request"}, status=403)
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        try:
            body = self._read_json()

            if path == "/api/settings":
                def _upd(s: Dict[str, Any]) -> None:
                    for k in ("strategy", "default_target", "last_active_profile"):
                        if k in body:
                            s[k] = body[k]
                    if "workspace_bindings" in body and isinstance(body["workspace_bindings"], dict):
                        s["workspace_bindings"] = body["workspace_bindings"]
                    if "routing_policy" in body and isinstance(body["routing_policy"], dict):
                        s.setdefault("routing_policy", {}).update(body["routing_policy"])
                    if "ui_prefs" in body and isinstance(body["ui_prefs"], dict):
                        s.setdefault("ui_prefs", {}).update(body["ui_prefs"])
                st = update_state(_upd)
                return self._send_json({"ok": True, "state": st})

            parts = [p for p in path.split("/") if p]
            if len(parts) == 4 and parts[0] == "api" and parts[1] == "profiles" and parts[3] == "meta":
                name = urllib.parse.unquote(parts[2])
                def _upd_meta(s: Dict[str, Any]) -> None:
                    meta = s["profiles_meta"].setdefault(name, {})
                    allowed = (
                        "label", "color", "group", "tags", "priority",
                        "enabled_in_rotation", "default_target", "cooldown_until",
                        "proxy_url", "tunnel_id", "notes",
                    )
                    for k in allowed:
                        if k in body:
                            meta[k] = body[k]
                st = update_state(_upd_meta)
                return self._send_json({"ok": True, "meta": st["profiles_meta"].get(name)})

            self._send_json({"error": "Endpoint not found"}, status=404)
        except Exception as exc:
            self._send_json({"ok": False, "error": str(exc)}, status=400)


def run_server(host: str = "127.0.0.1", port: int = 20129, open_browser: bool = True) -> None:
    stop_event = threading.Event()
    sched = threading.Thread(target=_background_scheduler_loop, args=(stop_event,), daemon=True)
    sched.start()

    httpd = ThreadingHTTPServer((host, port), WingHandler)
    url = f"http://{host}:{port}"
    print(f"Antigravity Wing server running at {url}")
    if open_browser:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down Antigravity Wing server.")
    finally:
        stop_event.set()
        stop_all_tunnels()
        httpd.server_close()


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Antigravity Wing Local Server")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=20129)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    run_server(host=args.host, port=args.port, open_browser=not args.no_browser)
