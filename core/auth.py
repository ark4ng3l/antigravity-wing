"""Cross-platform per-profile authentication isolation, email discovery, and agy login."""

from __future__ import annotations

import base64
import json
import os
import re
import shutil
import sqlite3
import subprocess
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, Optional

from .paths import (
    discover_products,
    get_platform,
    get_profile_dir,
    get_profile_user_data_dir,
    get_real_home,
    is_default_profile,
)
from .state import load_state

TOKEN_FILENAMES = (
    "jetski-standalone-oauth-token-unified",
    "antigravity-oauth-token",
    "jetski-standalone-oauth-token",
    "jetski-cli-oauth-token",
)

_LOGIN_SESSIONS: Dict[str, Dict[str, Any]] = {}
_LOGIN_LOCK = threading.Lock()
_LOGIN_LISTENERS: list[Callable[[Dict[str, Any]], None]] = []


def register_login_listener(cb: Callable[[Dict[str, Any]], None]) -> None:
    with _LOGIN_LOCK:
        if cb not in _LOGIN_LISTENERS:
            _LOGIN_LISTENERS.append(cb)


def unregister_login_listener(cb: Callable[[Dict[str, Any]], None]) -> None:
    with _LOGIN_LOCK:
        if cb in _LOGIN_LISTENERS:
            _LOGIN_LISTENERS.remove(cb)


def _notify_login_listeners(session: Dict[str, Any]) -> None:
    with _LOGIN_LOCK:
        cbs = list(_LOGIN_LISTENERS)
    snapshot = {
        "session_id": session["id"],
        "profile": session["profile"],
        "mode": session.get("mode", "no-browser"),
        "done": session["done"],
        "success": session["success"],
    }
    for cb in cbs:
        try:
            cb(snapshot)
        except Exception:
            pass


def _popen_hidden_flags() -> int:
    return subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0


def build_profile_env(profile_name: str, proxy_override: Optional[str] = None) -> Dict[str, str]:
    """Return OS-isolated environment variables (Windows, macOS, Linux XDG) plus optional proxy."""
    env = os.environ.copy()
    plat = get_platform()

    if is_default_profile(profile_name):
        real_home = get_real_home()
        env["HOME"] = str(real_home)
        if plat == "windows":
            env["USERPROFILE"] = str(real_home)
            env["APPDATA"] = str(real_home / "AppData" / "Roaming")
            env["LOCALAPPDATA"] = str(real_home / "AppData" / "Local")
        elif plat == "linux":
            env["XDG_CONFIG_HOME"] = str(real_home / ".config")
            env["XDG_CACHE_HOME"] = str(real_home / ".cache")
            env["XDG_DATA_HOME"] = str(real_home / ".local" / "share")
            env["XDG_STATE_HOME"] = str(real_home / ".local" / "state")
        env.pop("WSL_INTEROP", None)
    else:
        pdir = get_profile_dir(profile_name)
        env["HOME"] = str(pdir)
        env["WSL_INTEROP"] = "1"
        if plat == "windows":
            env["USERPROFILE"] = str(pdir)
            env["APPDATA"] = str(pdir / "AppData" / "Roaming")
            env["LOCALAPPDATA"] = str(pdir / "AppData" / "Local")
        elif plat == "linux":
            env["XDG_CONFIG_HOME"] = str(pdir / ".config")
            env["XDG_CACHE_HOME"] = str(pdir / ".cache")
            env["XDG_DATA_HOME"] = str(pdir / ".local" / "share")
            env["XDG_STATE_HOME"] = str(pdir / ".local" / "state")

    proxy_url = proxy_override
    if proxy_url is None:
        st = load_state()
        meta = (st.get("profiles_meta") or {}).get(profile_name) or {}
        explicit_proxy = (meta.get("proxy_url") or "").strip()
        if explicit_proxy:
            proxy_url = explicit_proxy
        else:
            tid_meta = meta.get("tunnel_id")
            if tid_meta in ("__none__", "direct"):
                proxy_url = None
            elif tid_meta or st.get("default_tunnel_id"):
                from .tunnels import resolve_proxy_for_profile
                proxy_url = resolve_proxy_for_profile(profile_name)
    if proxy_url and str(proxy_url).strip():
        px = str(proxy_url).strip()
        for k in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
            env[k] = px

    return env


def _decode_proto_varint(b: bytes, pos: int) -> tuple[int, int]:
    r, s = 0, 0
    while pos < len(b):
        x = b[pos]
        pos += 1
        r |= (x & 0x7F) << s
        if not (x & 0x80):
            return r, pos
        s += 7
    return r, pos


def _parse_proto_fields(b: bytes) -> Dict[int, list[Any]]:
    pos, out = 0, {}
    while pos < len(b):
        try:
            t, pos = _decode_proto_varint(b, pos)
            fn, wt = t >> 3, t & 7
            if wt == 0:
                val, pos = _decode_proto_varint(b, pos)
            elif wt == 2:
                ln, pos = _decode_proto_varint(b, pos)
                val = b[pos : pos + ln]
                pos += ln
            else:
                break
            out.setdefault(fn, []).append(val)
        except Exception:
            break
    return out


def _extract_email_from_json_blob(data: Any) -> str:
    if isinstance(data, dict):
        for key in ("id_token_email", "email", "account_email", "user_email"):
            val = data.get(key)
            if isinstance(val, str) and "@" in val:
                return val.strip()
        for v in data.values():
            found = _extract_email_from_json_blob(v)
            if found:
                return found
    elif isinstance(data, list):
        for item in data:
            found = _extract_email_from_json_blob(item)
            if found:
                return found
    return ""


def _state_db_candidates(profile_name: str) -> list[Path]:
    return [
        get_profile_user_data_dir(profile_name, "ide") / "User" / "globalStorage" / "state.vscdb",
        get_profile_user_data_dir(profile_name, "app") / "User" / "globalStorage" / "state.vscdb",
    ]


def get_profile_email(profile_name: str) -> str:
    """Detect signed-in Google account email from token files or legacy state.vscdb."""
    pdir = get_profile_dir(profile_name)
    gemini_dir = pdir / ".gemini"

    for fn in TOKEN_FILENAMES:
        tf = gemini_dir / fn
        if tf.exists():
            try:
                raw = tf.read_text(encoding="utf-8", errors="ignore").strip()
                if raw:
                    try:
                        obj = json.loads(raw)
                        email = _extract_email_from_json_blob(obj)
                        if email:
                            return email
                    except json.JSONDecodeError:
                        m = re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", raw)
                        if m:
                            return m.group(0)
            except OSError:
                pass

    for db in _state_db_candidates(profile_name):
        if not db.exists():
            continue
        try:
            conn = sqlite3.connect(f"{db.resolve().as_uri()}?mode=ro", uri=True)
            row = conn.execute(
                "SELECT value FROM ItemTable WHERE key='antigravityUnifiedStateSync.userStatus'"
            ).fetchone()
            conn.close()
            if row and row[0]:
                for item in _parse_proto_fields(base64.b64decode(row[0])).get(1, []):
                    ip = _parse_proto_fields(item)
                    if 3 in ip:
                        decoded = base64.b64decode(ip[3][0].decode("utf-8", errors="ignore")).decode(
                            "utf-8", errors="ignore"
                        )
                        m = re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", decoded)
                        if m:
                            return m.group(0)
        except Exception:
            pass
    return ""


def migrate_legacy_state_vscdb_token(profile_name: str) -> bool:
    """Recover OAuth token from legacy state.vscdb into per-profile .gemini token files if absent."""
    if is_default_profile(profile_name):
        return False
    pdir = get_profile_dir(profile_name)
    gemini_dir = pdir / ".gemini"
    if any((gemini_dir / fn).exists() for fn in TOKEN_FILENAMES):
        return False

    for db in _state_db_candidates(profile_name):
        if not db.exists():
            continue
        try:
            conn = sqlite3.connect(f"{db.resolve().as_uri()}?mode=ro", uri=True)
            row = conn.execute(
                "SELECT value FROM ItemTable WHERE key='antigravityUnifiedStateSync.oauthToken'"
            ).fetchone()
            if not row or not row[0]:
                conn.close()
                continue
            outer = _parse_proto_fields(base64.b64decode(row[0]))
            tok_blob = None
            for item in outer.get(1, []):
                ip = _parse_proto_fields(item)
                if 1 in ip and ip[1][0] == b"oauthTokenInfoSentinelKey":
                    tok_blob = base64.b64decode(_parse_proto_fields(ip[2][0])[1][0].decode("utf-8"))
            conn.close()
            if not tok_blob:
                continue
            tp = _parse_proto_fields(tok_blob)
            acc = tp.get(1, [b""])[0].decode("utf-8", errors="ignore")
            ttype = tp.get(2, [b"Bearer"])[0].decode("utf-8", errors="ignore")
            ref = tp.get(3, [b""])[0].decode("utf-8", errors="ignore")
            if not ref:
                continue
            email = get_profile_email(profile_name)
            payload = json.dumps({
                "token": {
                    "access_token": acc,
                    "token_type": ttype,
                    "refresh_token": ref,
                    "expiry": "2026-01-01T00:00:00Z",
                },
                "id_token_email": email,
            }) + "\n"
            gemini_dir.mkdir(parents=True, exist_ok=True)
            for fn in ("antigravity-oauth-token", "jetski-standalone-oauth-token", "jetski-cli-oauth-token"):
                (gemini_dir / fn).write_text(payload, encoding="utf-8")
            return True
        except Exception:
            continue
    return False


def ensure_auth_isolation(profile_name: str) -> None:
    """Prepare keyring-bypass markers, legacy recovery, and sync agy binary across Win/macOS/Linux."""
    if is_default_profile(profile_name):
        return

    pdir = get_profile_dir(profile_name)
    gemini_dir = pdir / ".gemini"
    cache_dir = gemini_dir / "cache"
    bin_dir = gemini_dir / "bin"
    cache_dir.mkdir(parents=True, exist_ok=True)
    bin_dir.mkdir(parents=True, exist_ok=True)

    future_ts = datetime(2099, 1, 1, 0, 0, 0, tzinfo=timezone.utc).timestamp()
    for marker in ("antigravity-keyring-unavailable", "jetski-cli-keyring-unavailable"):
        mp = cache_dir / marker
        try:
            mp.write_text("2099-01-01T00:00:00Z\n", encoding="utf-8")
            os.utime(mp, (future_ts, future_ts))
        except OSError:
            pass

    migrate_legacy_state_vscdb_token(profile_name)

    agy_name = "agy.exe" if get_platform() == "windows" else "agy"
    real_bin = get_real_home() / ".gemini" / "bin"
    src_agy = real_bin / agy_name
    if src_agy.exists():
        dst_agy = bin_dir / agy_name
        src_ver = real_bin / "agy.version.json"
        dst_ver = bin_dir / "agy.version.json"
        need_sync = not dst_agy.exists()
        if not need_sync and src_ver.exists():
            if not dst_ver.exists() or src_ver.read_bytes() != dst_ver.read_bytes():
                need_sync = True
        if need_sync:
            try:
                shutil.copy2(src_agy, dst_agy)
                if get_platform() != "windows":
                    os.chmod(dst_agy, 0o755)
                if src_ver.exists():
                    shutil.copy2(src_ver, dst_ver)
            except OSError:
                pass


def get_agy_binary(profile_name: str) -> Optional[str]:
    agy_name = "agy.exe" if get_platform() == "windows" else "agy"
    if not is_default_profile(profile_name):
        p_agy = get_profile_dir(profile_name) / ".gemini" / "bin" / agy_name
        if p_agy.exists():
            return str(p_agy)
    products = discover_products()
    return products["cli"]["path"]


def check_cli_auth_status(profile_name: str, timeout: int = 10) -> Dict[str, Any]:
    agy = get_agy_binary(profile_name)
    if not agy:
        return {"signed_in": False, "email": None, "raw": "agy binary not found"}

    env = build_profile_env(profile_name)
    try:
        proc = subprocess.run(
            [agy, "login", "--status"],
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout,
            creationflags=_popen_hidden_flags(),
        )
        out = ((proc.stdout or "") + "\n" + (proc.stderr or "")).strip()
        m = re.search(r"Signed in as\s+([^\s(]+@[^\s(]+)", out, re.IGNORECASE)
        email = m.group(1) if m else None
        return {
            "signed_in": proc.returncode == 0,
            "email": email,
            "raw": out,
        }
    except Exception as exc:
        return {"signed_in": False, "email": None, "raw": str(exc)}


def start_cli_login(profile_name: str, no_browser: bool = False) -> Dict[str, Any]:
    ensure_auth_isolation(profile_name)
    agy = get_agy_binary(profile_name)
    if not agy:
        return {"ok": False, "error": "agy CLI binary not found on this machine"}

    env = build_profile_env(profile_name)
    flags = _popen_hidden_flags()

    if not no_browser:
        sid = str(uuid.uuid4())[:8]
        proc = subprocess.Popen([agy, "login"], env=env, creationflags=flags)
        session: Dict[str, Any] = {
            "id": sid,
            "profile": profile_name,
            "mode": "browser",
            "proc": proc,
            "url": None,
            "logs": ["Browser OAuth flow started."],
            "done": False,
            "success": False,
        }
        with _LOGIN_LOCK:
            _LOGIN_SESSIONS[sid] = session

        def _wait_browser():
            rc = proc.wait()
            session["done"] = True
            session["success"] = rc == 0
            session["logs"].append(
                "Browser login completed successfully." if rc == 0 else f"Browser login exited with code {rc}."
            )
            _notify_login_listeners(session)

        threading.Thread(target=_wait_browser, daemon=True).start()
        return {
            "ok": True,
            "mode": "browser",
            "session_id": sid,
            "message": "Browser OAuth flow started for profile.",
        }

    sid = str(uuid.uuid4())[:8]
    proc = subprocess.Popen(
        [agy, "login", "--no-browser"],
        env=env,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
        creationflags=flags,
    )

    session = {
        "id": sid,
        "profile": profile_name,
        "mode": "no-browser",
        "proc": proc,
        "url": None,
        "logs": [],
        "done": False,
        "success": False,
    }
    with _LOGIN_LOCK:
        _LOGIN_SESSIONS[sid] = session

    def _reader():
        assert proc.stdout is not None
        for line in proc.stdout:
            clean = line.strip()
            if clean:
                session["logs"].append(clean)
                m = re.search(r"(https://accounts\.google\.com/\S+|https://\S+)", clean)
                if m and not session["url"]:
                    session["url"] = m.group(1)
        rc = proc.wait()
        session["done"] = True
        session["success"] = rc == 0
        _notify_login_listeners(session)

    threading.Thread(target=_reader, daemon=True).start()
    for _ in range(30):
        if session["url"] or session["done"]:
            break
        threading.Event().wait(0.1)

    return {
        "ok": True,
        "mode": "no-browser",
        "session_id": sid,
        "auth_url": session["url"],
        "logs": session["logs"][-5:],
    }


def submit_cli_login_code(session_id: str, code: str) -> Dict[str, Any]:
    with _LOGIN_LOCK:
        session = _LOGIN_SESSIONS.get(session_id)
    if not session:
        return {"ok": False, "error": "Login session not found or expired"}

    proc = session["proc"]
    if proc.poll() is not None:
        return {"ok": session["success"], "done": True, "logs": session["logs"][-8:]}

    try:
        assert proc.stdin is not None
        proc.stdin.write(code.strip() + "\n")
        proc.stdin.flush()
    except Exception as exc:
        return {"ok": False, "error": str(exc)}

    for _ in range(50):
        if session["done"]:
            break
        threading.Event().wait(0.1)

    return {
        "ok": bool(session["success"]) if session["done"] else True,
        "done": session["done"],
        "logs": session["logs"][-10:],
    }


def get_cli_login_session(session_id: str) -> Optional[Dict[str, Any]]:
    with _LOGIN_LOCK:
        session = _LOGIN_SESSIONS.get(session_id)
        if not session:
            return None
        return {
            "session_id": session["id"],
            "profile": session["profile"],
            "mode": session.get("mode", "no-browser"),
            "auth_url": session["url"],
            "done": session["done"],
            "success": session["success"],
            "logs": session["logs"][-10:],
        }
