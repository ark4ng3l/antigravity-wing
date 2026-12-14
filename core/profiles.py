"""Cross-platform profile lifecycle, shortcuts, multi-surface launcher, and integrations."""

from __future__ import annotations

import json
import os
import shlex
import shutil
import signal
import subprocess
import threading
import time
import urllib.parse
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from .auth import build_profile_env, check_cli_auth_status, ensure_auth_isolation, get_profile_email
from .conversations import count_conversations
from .paths import (
    discover_products,
    get_base_dir,
    get_default_extensions_dir,
    get_default_user_data_dir,
    get_platform,
    get_profile_dir,
    get_profile_user_data_dir,
    get_real_home,
    get_recovery_dir,
    get_templates_dir,
    is_default_profile,
    require_valid_profile_name,
    validate_profile_name,
)
from .quota import get_cached_quota
from .state import load_state, update_state

ROOT_DIR = Path(__file__).resolve().parent.parent
_DEFAULT_CLI_EMAIL_CACHE: Dict[str, Any] = {"ts": 0.0, "email": "", "refreshing": False}
_DEFAULT_TOP_LEVEL_EXES = {"antigravity.exe", "antigravity", "antigravity ide.exe", "antigravity-ide", "agy.exe", "agy"}
_PROC_LOCK = threading.Lock()
_PROC_CACHE: Dict[str, Any] = {"ts": 0.0, "procs": [], "populated": False, "refreshing": False}
_BG_REFRESH_LISTENERS: list[Callable[[], None]] = []


def invalidate_default_email_cache() -> None:
    _DEFAULT_CLI_EMAIL_CACHE.update({"ts": 0.0, "email": "", "refreshing": False})


def invalidate_process_cache() -> None:
    with _PROC_LOCK:
        _PROC_CACHE["ts"] = 0.0


def register_bg_refresh_listener(cb: Callable[[], None]) -> None:
    if cb not in _BG_REFRESH_LISTENERS:
        _BG_REFRESH_LISTENERS.append(cb)


def _notify_bg_refresh() -> None:
    for cb in list(_BG_REFRESH_LISTENERS):
        try:
            cb()
        except Exception:
            pass


def _ps_quote(val: str) -> str:
    return "'" + str(val).replace("'", "''") + "'"


def _match_profile_process(pr: Dict[str, Any], p_norm: str, is_def: bool) -> Optional[str]:
    """Return surface name ('ide'|'app'|'cli') if process belongs to this profile, else None."""
    cmd = (pr.get("CommandLine") or "").lower()
    pname = (pr.get("Name") or "").lower()
    exe_base = Path(pr.get("ExecutablePath") or pr.get("Name") or "").name.lower()

    if is_def:
        if "antigravityprofiles" in cmd or "--import=" in cmd or "sidecar_sdk" in cmd:
            return None
        def_app = str(get_default_user_data_dir("app")).lower()
        def_ide = str(get_default_user_data_dir("ide")).lower()
        if "--user-data-dir" in cmd:
            if def_ide in cmd:
                return "ide"
            if def_app in cmd:
                return "app"
            return None
        if "--type=" in cmd:
            return None
        if pname in ("agy.exe", "agy") or exe_base in ("agy.exe", "agy"):
            return "cli"
        # Top-level GUI process without --user-data-dir matches Default only if Default user data exists under real_home
        if exe_base == "antigravity ide.exe" or pname == "antigravity ide.exe":
            return "ide" if Path(def_ide).exists() else None
        if exe_base in ("antigravity.exe", "antigravity") or pname in ("antigravity.exe", "antigravity"):
            return "app" if (Path(def_app).exists() and os.environ.get("ANTIGRAVITY_WING_REAL_HOME") is None) else None
        return None

    matched_path = (
        (p_norm + os.sep) in cmd
        or (p_norm + "/") in cmd
        or cmd.endswith(p_norm)
        or f'"{p_norm}"' in cmd
        or f"'{p_norm}'" in cmd
        or p_norm in (pr.get("ExecutablePath") or "").lower()
    )
    if not matched_path:
        return None

    if "antigravity ide" in pname or "antigravity-ide" in cmd or exe_base == "antigravity ide.exe":
        return "ide"
    if "antigravity" in pname or "antigravity" in cmd or exe_base in ("antigravity.exe", "antigravity"):
        return "app"
    if "agy" in pname or exe_base in ("agy.exe", "agy"):
        return "cli"
    return None


def _hidden_flags() -> int:
    return subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0


def get_folder_size_bytes(path: Path) -> int:
    total = 0
    try:
        for entry in os.scandir(path):
            try:
                if entry.is_symlink():
                    continue
                if entry.is_file(follow_symlinks=False):
                    total += entry.stat(follow_symlinks=False).st_size
                elif entry.is_dir(follow_symlinks=False):
                    total += get_folder_size_bytes(Path(entry.path))
            except OSError:
                continue
    except OSError:
        pass
    return total


def format_size(size_bytes: int) -> str:
    if size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    if size_bytes < 1024 * 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.1f} MB"
    return f"{size_bytes / (1024 * 1024 * 1024):.2f} GB"


def _create_link_with_junction_fallback(src: Path, dst: Path) -> bool:
    if not src.exists() or dst.exists():
        return dst.exists()
    dst.parent.mkdir(parents=True, exist_ok=True)
    try:
        os.symlink(src, dst, target_is_directory=src.is_dir())
        return True
    except OSError:
        if os.name == "nt" and src.is_dir():
            res = subprocess.run(
                ["cmd.exe", "/c", "mklink", "/J", str(dst), str(src)],
                capture_output=True,
                text=True,
                creationflags=_hidden_flags(),
            )
            return res.returncode == 0
        if src.is_file():
            try:
                shutil.copy2(src, dst)
                return True
            except OSError:
                return False
    return False


def _unlink_reparse_points(root: Path) -> None:
    if not root.exists():
        return
    if os.name == "nt":
        for dirpath, dirnames, filenames in os.walk(root, topdown=True, followlinks=False):
            dp = Path(dirpath)
            for d in list(dirnames):
                cand = dp / d
                try:
                    is_reparse = cand.is_symlink() or bool(cand.stat(follow_symlinks=False).st_file_attributes & 0x400)
                except OSError:
                    is_reparse = cand.is_symlink()
                if is_reparse:
                    try:
                        os.rmdir(cand) if cand.is_dir() else cand.unlink(missing_ok=True)
                    except OSError:
                        subprocess.run(["cmd.exe", "/c", "rmdir", str(cand)], capture_output=True, creationflags=_hidden_flags())
                    dirnames.remove(d)
            for f in filenames:
                cf = dp / f
                if cf.is_symlink():
                    cf.unlink(missing_ok=True)
    else:
        for dirpath, dirnames, filenames in os.walk(root, topdown=True, followlinks=False):
            dp = Path(dirpath)
            for d in list(dirnames):
                cand = dp / d
                if cand.is_symlink():
                    cand.unlink(missing_ok=True)
                    dirnames.remove(d)
            for f in filenames:
                cf = dp / f
                if cf.is_symlink():
                    cf.unlink(missing_ok=True)


def _get_running_processes_map() -> List[Dict[str, Any]]:
    """Query active Antigravity/agy processes across Windows, macOS, and Linux."""
    if get_platform() == "windows" and os.name == "nt":
        ps_script = (
            "Get-CimInstance Win32_Process | "
            "Where-Object { $_.Name -match 'Antigravity|agy|Code|electron|msedgewebview2' } | "
            "Select-Object ProcessId, ParentProcessId, Name, CommandLine, ExecutablePath | ConvertTo-Json -Compress"
        )
        try:
            proc = subprocess.run(
                ["powershell", "-NoProfile", "-Command", ps_script],
                capture_output=True,
                text=True,
                timeout=6,
                creationflags=_hidden_flags(),
            )
            raw = (proc.stdout or "").strip()
            if not raw:
                return []
            parsed = json.loads(raw)
            return parsed if isinstance(parsed, list) else [parsed]
        except Exception:
            return []

    # POSIX (macOS + Linux): `ps -eo pid=,ppid=,comm=,args=`
    try:
        proc = subprocess.run(
            ["ps", "-eo", "pid=,ppid=,comm=,args="],
            capture_output=True,
            text=True,
            timeout=5,
        )
        if proc.returncode != 0:
            return []
        out = []
        for line in proc.stdout.splitlines():
            parts = line.strip().split(None, 3)
            if len(parts) < 3:
                continue
            pid_s, ppid_s, comm = parts[0], parts[1], parts[2]
            cmd = parts[3] if len(parts) > 3 else comm
            low = f"{comm} {cmd}".lower()
            if any(k in low for k in ("antigravity", "agy", "electron")):
                try:
                    out.append({
                        "ProcessId": int(pid_s),
                        "ParentProcessId": int(ppid_s),
                        "Name": comm,
                        "CommandLine": cmd,
                        "ExecutablePath": comm,
                    })
                except ValueError:
                    pass
        return out
    except Exception:
        return []


def get_running_processes_cached(max_age: float = 3.0, allow_stale: bool = False) -> List[Dict[str, Any]]:
    now = time.monotonic()
    with _PROC_LOCK:
        populated = bool(_PROC_CACHE["populated"])
        fresh = populated and (now - float(_PROC_CACHE["ts"])) < max_age
        if fresh:
            return list(_PROC_CACHE["procs"])
        if allow_stale:
            snapshot = list(_PROC_CACHE["procs"])
            if not _PROC_CACHE["refreshing"]:
                _PROC_CACHE["refreshing"] = True

                def _bg_scan() -> None:
                    try:
                        procs = _get_running_processes_map()
                        changed = False
                        with _PROC_LOCK:
                            changed = (procs != _PROC_CACHE["procs"]) or not _PROC_CACHE["populated"]
                            _PROC_CACHE.update({"ts": time.monotonic(), "procs": procs, "populated": True})
                        if changed:
                            _notify_bg_refresh()
                    finally:
                        with _PROC_LOCK:
                            _PROC_CACHE["refreshing"] = False

                threading.Thread(target=_bg_scan, daemon=True).start()
            return snapshot

    procs = _get_running_processes_map()
    with _PROC_LOCK:
        _PROC_CACHE.update({"ts": time.monotonic(), "procs": procs, "populated": True, "refreshing": False})
    return list(procs)


def get_profile_process_ids(profile_name: str) -> List[int]:
    require_valid_profile_name(profile_name, allow_default=True)
    pdir = get_profile_dir(profile_name)
    is_def = is_default_profile(profile_name)
    p_norm = str(pdir).lower()
    procs = get_running_processes_cached(max_age=0.5, allow_stale=False)
    pids = set()

    for pr in procs:
        if _match_profile_process(pr, p_norm, is_def) and pr.get("ProcessId"):
            pids.add(int(pr["ProcessId"]))
    return sorted(pids)


def terminate_profile_processes(profile_name: str) -> int:
    if is_default_profile(profile_name):
        return 0
    pids = get_profile_process_ids(profile_name)
    if not pids:
        return 0
    killed = 0
    for pid in pids:
        try:
            if os.name == "nt":
                subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True, creationflags=_hidden_flags())
            else:
                os.kill(pid, signal.SIGTERM)
            killed += 1
        except Exception:
            pass
    if killed:
        time.sleep(0.7)
        if os.name != "nt":
            for pid in pids:
                try:
                    os.kill(pid, signal.SIGKILL)
                except OSError:
                    pass
    invalidate_process_cache()
    return killed


def list_profile_names(include_default: bool = True) -> List[str]:
    names: List[str] = ["Default"] if include_default else []
    base = get_base_dir()
    if base.exists():
        for entry in sorted(base.iterdir(), key=lambda p: p.name.lower()):
            if entry.is_dir() and not entry.name.startswith("."):
                names.append(entry.name)
    return names


def classify_profile_health(profile: Dict[str, Any], max_cache_age: int = 1800) -> str:
    meta = profile.get("meta") or {}
    if not meta.get("enabled_in_rotation", True):
        return "disabled"
    cd = meta.get("cooldown_until")
    if cd:
        try:
            if datetime.fromisoformat(cd.replace("Z", "+00:00")) > datetime.now(timezone.utc):
                return "cooldown"
        except Exception:
            pass
    q = profile.get("quota") or {}
    st = q.get("status")
    if st == "not_signed_in":
        return "needs_attention"
    if st == "error" and not q.get("stale_from_error"):
        return "needs_attention"
    if st != "ok" or q.get("is_due"):
        return "stale"
    return "healthy"


def list_profiles_detailed(
    include_sizes: bool = False,
    state: Optional[Dict[str, Any]] = None,
    include_processes: bool = True,
    include_convo_count: bool = True,
    allow_stale: bool = False,
) -> List[Dict[str, Any]]:
    state = state if state is not None else load_state()
    meta_map = state.get("profiles_meta", {})
    max_age = int((state.get("routing_policy") or {}).get("max_cache_age_seconds", 1800))
    procs = get_running_processes_cached(max_age=3.0, allow_stale=allow_stale) if include_processes else []
    names = list_profile_names(include_default=True)
    results: List[Dict[str, Any]] = []

    for name in names:
        pdir = get_profile_dir(name)
        is_def = is_default_profile(name)
        auth_only = (not is_def) and (pdir / ".auth-only").exists()
        email = get_profile_email(name)
        if not email and is_def:
            now_mono = time.monotonic()
            ttl = 120.0 if _DEFAULT_CLI_EMAIL_CACHE["email"] else 10.0
            if (now_mono - _DEFAULT_CLI_EMAIL_CACHE["ts"]) > ttl:
                if allow_stale:
                    if not _DEFAULT_CLI_EMAIL_CACHE["refreshing"]:
                        _DEFAULT_CLI_EMAIL_CACHE["refreshing"] = True

                        def _bg_email() -> None:
                            try:
                                cli_stat = check_cli_auth_status(name, timeout=2)
                                new_email = cli_stat.get("email") or ""
                                prev_email = _DEFAULT_CLI_EMAIL_CACHE.get("email") or ""
                                _DEFAULT_CLI_EMAIL_CACHE.update({"ts": time.monotonic(), "email": new_email})
                                if new_email != prev_email:
                                    _notify_bg_refresh()
                            finally:
                                _DEFAULT_CLI_EMAIL_CACHE["refreshing"] = False

                        threading.Thread(target=_bg_email, daemon=True).start()
                else:
                    cli_stat = check_cli_auth_status(name, timeout=2)
                    _DEFAULT_CLI_EMAIL_CACHE.update({"ts": now_mono, "email": cli_stat.get("email") or ""})
            email = _DEFAULT_CLI_EMAIL_CACHE["email"]

        running_surfaces: List[str] = []
        p_norm = str(pdir).lower()
        for pr in procs:
            surf = _match_profile_process(pr, p_norm, is_def)
            if surf:
                running_surfaces.append(surf)

        running_surfaces = sorted(set(running_surfaces))
        meta = {
            "label": name,
            "color": "#6366f1" if is_def else "#10b981",
            "group": "Default" if is_def else "General",
            "tags": [],
            "priority": 10,
            "enabled_in_rotation": True,
            "default_target": "auto",
            "cooldown_until": None,
            "proxy_url": "",
            "tunnel_id": None,
            "notes": "",
            **(meta_map.get(name) or {}),
        }

        quota = get_cached_quota(name, state=state)
        convo_count = count_conversations(name) if include_convo_count else 0
        size_bytes = get_folder_size_bytes(pdir) if (include_sizes and not is_def) else None

        item = {
            "name": name,
            "is_default": is_def,
            "path": str(pdir),
            "mode": "default" if is_def else ("auth-only" if auth_only else "full"),
            "email": email,
            "running_surfaces": running_surfaces,
            "is_running": len(running_surfaces) > 0,
            "convo_count": convo_count,
            "size_bytes": size_bytes,
            "size_formatted": format_size(size_bytes) if size_bytes is not None else None,
            "quota": quota,
            "meta": meta,
        }
        item["health"] = classify_profile_health(item, max_cache_age=max_age)
        results.append(item)

    return results


def create_profile_shortcut(profile_name: str) -> Optional[str]:
    """Create a desktop/menu launcher for Windows (.lnk), macOS (.app), or Linux (.desktop)."""
    if is_default_profile(profile_name):
        return None
    plat = get_platform()
    real_home = get_real_home()
    wing_script = ROOT_DIR / "wing.py"

    if plat == "windows":
        shortcut_path = (
            real_home / "AppData" / "Roaming" / "Microsoft" / "Windows" / "Start Menu" / "Programs"
            / f"Antigravity Wing - {profile_name}.lnk"
        )
        shortcut_path.parent.mkdir(parents=True, exist_ok=True)
        arg_str = f'"{wing_script}" launch {profile_name}'
        ps = (
            f"$Wsh = New-Object -ComObject WScript.Shell; "
            f"$S = $Wsh.CreateShortcut({_ps_quote(str(shortcut_path))}); "
            f"$S.TargetPath = 'python.exe'; "
            f"$S.Arguments = {_ps_quote(arg_str)}; "
            f"$S.WorkingDirectory = {_ps_quote(str(ROOT_DIR))}; "
            f"$S.Save()"
        )
        try:
            subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, creationflags=_hidden_flags())
            return str(shortcut_path) if shortcut_path.exists() else None
        except Exception:
            return None

    if plat == "darwin":
        app_dir = real_home / "Applications" / f"Antigravity Wing - {profile_name}.app"
        macos_dir = app_dir / "Contents" / "MacOS"
        res_dir = app_dir / "Contents" / "Resources"
        macos_dir.mkdir(parents=True, exist_ok=True)
        res_dir.mkdir(parents=True, exist_ok=True)
        run_script = macos_dir / "run"
        run_script.write_text(
            f"#!/usr/bin/env bash\nexport ANTIGRAVITY_WING_HOME={shlex.quote(str(get_base_dir()))}\n"
            f"exec python3 {shlex.quote(str(wing_script))} launch {shlex.quote(profile_name)} \"$@\"\n",
            encoding="utf-8",
        )
        os.chmod(run_script, 0o755)
        plist = (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">\n'
            '<plist version="1.0"><dict>'
            '<key>CFBundleExecutable</key><string>run</string>'
            f'<key>CFBundleIdentifier</key><string>com.antigravity.wing.{profile_name}</string>'
            f'<key>CFBundleName</key><string>Antigravity Wing {profile_name}</string>'
            '<key>CFBundlePackageType</key><string>APPL</string>'
            '</dict></plist>\n'
        )
        (app_dir / "Contents" / "Info.plist").write_text(plist, encoding="utf-8")
        return str(app_dir)

    # Linux (.desktop file + launcher script)
    launcher_dir = real_home / ".local" / "share" / "antigravity-wing" / "launchers"
    launcher_dir.mkdir(parents=True, exist_ok=True)
    launcher_sh = launcher_dir / f"{profile_name}.sh"
    launcher_sh.write_text(
        f"#!/usr/bin/env sh\nexport ANTIGRAVITY_WING_HOME={shlex.quote(str(get_base_dir()))}\n"
        f"exec python3 {shlex.quote(str(wing_script))} launch {shlex.quote(profile_name)} \"$@\"\n",
        encoding="utf-8",
    )
    os.chmod(launcher_sh, 0o755)
    desktop_file = real_home / ".local" / "share" / "applications" / f"antigravity-wing-{profile_name}.desktop"
    desktop_file.parent.mkdir(parents=True, exist_ok=True)
    desktop_file.write_text(
        "[Desktop Entry]\n"
        "Version=1.0\n"
        "Type=Application\n"
        f"Name=Antigravity Wing - {profile_name}\n"
        f"Comment=Launch {profile_name} Antigravity profile\n"
        f"Exec={shlex.quote(str(launcher_sh))} %F\n"
        "Icon=antigravity-ide\n"
        "Terminal=false\n"
        "Categories=Development;IDE;\n",
        encoding="utf-8",
    )
    return str(desktop_file)


# Backward-compatible alias
create_windows_shortcut = create_profile_shortcut


def _ensure_os_profile_layout(pdir: Path) -> None:
    plat = get_platform()
    if plat == "windows":
        (pdir / "AppData" / "Local").mkdir(parents=True, exist_ok=True)
    elif plat == "darwin":
        keychains_src = get_real_home() / "Library" / "Keychains"
        keychains_dst = pdir / "Library" / "Keychains"
        keychains_dst.parent.mkdir(parents=True, exist_ok=True)
        if keychains_src.exists() and not keychains_dst.exists():
            try:
                os.symlink(keychains_src, keychains_dst, target_is_directory=True)
            except OSError:
                pass
    else:
        for sub in (".config", ".cache", ".local/share", ".local/state"):
            (pdir / sub).mkdir(parents=True, exist_ok=True)


def _link_auth_only_profile(name: str, pdir: Path) -> None:
    """Link shared settings, keybindings, snippets, and extensions from Default."""
    for surface in ("ide", "app"):
        user_dir = get_profile_user_data_dir(name, surface) / "User"
        user_dir.mkdir(parents=True, exist_ok=True)
        def_data = get_default_user_data_dir(surface) / "User"
        if def_data.exists():
            for item in ("settings.json", "keybindings.json", "snippets"):
                _create_link_with_junction_fallback(def_data / item, user_dir / item)

    def_ext_ide = get_default_extensions_dir("ide")
    def_ext_app = get_default_extensions_dir("app")
    _create_link_with_junction_fallback(def_ext_ide, pdir / ".antigravity-ide" / "extensions")
    _create_link_with_junction_fallback(
        def_ext_app if def_ext_app.exists() else def_ext_ide,
        pdir / ".antigravity" / "extensions",
    )


def create_profile(
    name: str,
    auth_only: bool = False,
    from_template: Optional[str] = None,
    make_shortcut: bool = False,
) -> Dict[str, Any]:
    if not validate_profile_name(name):
        raise ValueError("Profile name must start with alphanumeric and contain only letters, numbers, or hyphens.")
    base = get_base_dir()
    base.mkdir(parents=True, exist_ok=True)
    pdir = base / name
    if pdir.exists():
        raise FileExistsError(f"Profile '{name}' already exists.")

    if from_template:
        tpl = get_templates_dir() / from_template
        if not tpl.exists():
            raise FileNotFoundError(f"Template '{from_template}' does not exist.")
        shutil.copytree(tpl, pdir, symlinks=True)
    elif auth_only:
        pdir.mkdir(parents=True, exist_ok=True)
        (pdir / ".auth-only").write_text("", encoding="utf-8")
        _ensure_os_profile_layout(pdir)
        _link_auth_only_profile(name, pdir)
    else:
        _ensure_os_profile_layout(pdir)
        (pdir / ".antigravity-ide" / "extensions").mkdir(parents=True, exist_ok=True)
        (pdir / ".antigravity" / "extensions").mkdir(parents=True, exist_ok=True)
        (get_profile_user_data_dir(name, "ide") / "User").mkdir(parents=True, exist_ok=True)
        (get_profile_user_data_dir(name, "app") / "User").mkdir(parents=True, exist_ok=True)

    ensure_auth_isolation(name)
    sc = create_profile_shortcut(name) if make_shortcut else None
    return {"ok": True, "name": name, "path": str(pdir), "auth_only": auth_only, "shortcut": sc}


def clone_profile(src_name: str, dest_name: str) -> Dict[str, Any]:
    require_valid_profile_name(src_name, allow_default=False)
    if not validate_profile_name(dest_name):
        raise ValueError("Invalid destination profile name.")
    src_dir = get_profile_dir(src_name)
    if is_default_profile(src_name) or not src_dir.exists():
        raise FileNotFoundError(f"Source profile '{src_name}' not found.")
    dest_dir = get_base_dir() / dest_name
    if dest_dir.exists():
        raise FileExistsError(f"Profile '{dest_name}' already exists.")
    shutil.copytree(src_dir, dest_dir, symlinks=True)
    ensure_auth_isolation(dest_name)
    return {"ok": True, "source": src_name, "dest": dest_name}


def rename_profile(old_name: str, new_name: str, force_unlock: bool = True) -> Dict[str, Any]:
    if is_default_profile(old_name) or is_default_profile(new_name):
        raise ValueError("Cannot rename the Default system profile.")
    require_valid_profile_name(old_name, allow_default=False)
    if not validate_profile_name(new_name):
        raise ValueError("Invalid new profile name.")
    old_dir = get_profile_dir(old_name)
    new_dir = get_base_dir() / new_name
    if not old_dir.exists():
        raise FileNotFoundError(f"Profile '{old_name}' not found.")
    if new_dir.exists():
        raise FileExistsError(f"Profile '{new_name}' already exists.")

    if force_unlock:
        terminate_profile_processes(old_name)

    old_dir.rename(new_dir)

    def _migrate(s: Dict[str, Any]) -> None:
        if old_name in s["profiles_meta"]:
            s["profiles_meta"][new_name] = s["profiles_meta"].pop(old_name)
        if old_name in s["quota_cache"]:
            s["quota_cache"][new_name] = s["quota_cache"].pop(old_name)
        if old_name in s.get("quota_history", {}):
            s["quota_history"][new_name] = s["quota_history"].pop(old_name)
        if s.get("last_active_profile") == old_name:
            s["last_active_profile"] = new_name
        for ws, prof in list((s.get("workspace_bindings") or {}).items()):
            if prof == old_name:
                s["workspace_bindings"][ws] = new_name

    update_state(_migrate)
    return {"ok": True, "old": old_name, "new": new_name}


def delete_profile(name: str, force_unlock: bool = True, soft_delete: bool = True) -> Dict[str, Any]:
    if is_default_profile(name):
        raise ValueError("Cannot delete the Default system profile.")
    require_valid_profile_name(name, allow_default=False)
    pdir = get_profile_dir(name)
    if not pdir.exists():
        raise FileNotFoundError(f"Profile '{name}' not found.")

    killed = terminate_profile_processes(name) if force_unlock else 0
    _unlink_reparse_points(pdir)

    recovery_path = None
    if soft_delete:
        rec_root = get_recovery_dir()
        rec_root.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        dst = rec_root / f"{stamp}__{name}"
        shutil.move(str(pdir), str(dst))
        recovery_path = str(dst)
    else:
        shutil.rmtree(pdir)

    update_state(lambda s: (
        s["profiles_meta"].pop(name, None),
        s["quota_cache"].pop(name, None),
        s.get("quota_history", {}).pop(name, None),
    ))
    return {"ok": True, "deleted": name, "killed_processes": killed, "recovery_path": recovery_path}


def list_recovery_profiles() -> List[Dict[str, str]]:
    rdir = get_recovery_dir()
    if not rdir.exists():
        return []
    out = []
    for entry in sorted(rdir.iterdir(), reverse=True):
        if entry.is_dir() and "__" in entry.name:
            ts, orig = entry.name.split("__", 1)
            out.append({"folder": entry.name, "original_name": orig, "deleted_at": ts, "path": str(entry)})
    return out


def restore_recovery_profile(folder_name: str, new_name: Optional[str] = None) -> Dict[str, Any]:
    rdir = get_recovery_dir() / folder_name
    if not rdir.exists():
        raise FileNotFoundError("Recovery entry not found.")
    orig = folder_name.split("__", 1)[1] if "__" in folder_name else folder_name
    target_name = new_name or orig
    if not validate_profile_name(target_name):
        raise ValueError("Invalid target profile name.")
    dst = get_base_dir() / target_name
    if dst.exists():
        raise FileExistsError(f"Profile '{target_name}' already exists.")
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(rdir), str(dst))
    if (dst / ".auth-only").exists():
        _link_auth_only_profile(target_name, dst)
    ensure_auth_isolation(target_name)
    return {"ok": True, "restored_as": target_name}


def sync_settings_from_default(target_profile: str, include_skills: bool = True) -> Dict[str, Any]:
    if is_default_profile(target_profile):
        raise ValueError("Target cannot be Default profile.")
    require_valid_profile_name(target_profile, allow_default=False)
    pdir = get_profile_dir(target_profile)
    if not pdir.exists():
        raise FileNotFoundError(f"Profile '{target_profile}' does not exist.")

    copied: List[str] = []
    for surface in ("ide", "app"):
        src_user = get_default_user_data_dir(surface) / "User"
        dst_user = get_profile_user_data_dir(target_profile, surface) / "User"
        if src_user.exists():
            dst_user.mkdir(parents=True, exist_ok=True)
            for item in ("settings.json", "keybindings.json", "snippets"):
                src = src_user / item
                dst = dst_user / item
                if not src.exists() or dst.is_symlink():
                    continue
                if src.is_dir():
                    if dst.exists():
                        shutil.rmtree(dst)
                    shutil.copytree(src, dst)
                else:
                    shutil.copy2(src, dst)
                copied.append(f"{surface}/User/{item}")

    if include_skills:
        real_skills = get_real_home() / ".agents" / "skills"
        dst_skills = pdir / ".agents" / "skills"
        if real_skills.exists():
            dst_skills.parent.mkdir(parents=True, exist_ok=True)
            if dst_skills.exists() and not dst_skills.is_symlink():
                shutil.rmtree(dst_skills)
            if not dst_skills.exists():
                shutil.copytree(real_skills, dst_skills)
            copied.append(".agents/skills")

    return {"ok": True, "profile": target_profile, "synced": copied}


def _launch_posix_terminal(agy_path: str, env: Dict[str, str], workspace: Optional[str], extra_args: Optional[List[str]]) -> None:
    plat = get_platform()
    cmd_args = [shlex.quote(agy_path)]
    if workspace:
        cmd_args.extend(["--add-dir", shlex.quote(workspace)])
    if extra_args:
        cmd_args.extend(shlex.quote(a) for a in extra_args)
    full_cmd = " ".join(cmd_args)

    if plat == "darwin":
        cd_part = f"cd {shlex.quote(workspace)} && " if workspace and Path(workspace).exists() else ""
        # Write tiny launcher env or run via Terminal.app AppleScript
        env_exports = " ".join(
            f"{k}={shlex.quote(env[k])}"
            for k in ("HOME", "WSL_INTEROP", "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY")
            if env.get(k)
        )
        osa_cmd = f'{cd_part}{env_exports} {full_cmd}'.replace("\\", "\\\\").replace('"', '\\"')
        subprocess.Popen(["osascript", "-e", f'tell application "Terminal" to do script "{osa_cmd}"'])
        return

    # Linux terminal emulators across GNOME, KDE, XFCE, Arch, etc.
    cwd = workspace if workspace and Path(workspace).exists() else None
    terminals = [
        ("x-terminal-emulator", ["-e"]),
        ("gnome-terminal", ["--"]),
        ("konsole", ["-e"]),
        ("xfce4-terminal", ["-e"]),
        ("alacritty", ["-e"]),
        ("kitty", []),
        ("wezterm", ["start", "--"]),
        ("xterm", ["-e"]),
    ]
    for term_bin, flag in terminals:
        found = shutil.which(term_bin)
        if found:
            inner = [agy_path] + (["--add-dir", workspace] if workspace else []) + (extra_args or [])
            if term_bin == "xfce4-terminal":
                subprocess.Popen([found, "-e", full_cmd], env=env, cwd=cwd)
            else:
                subprocess.Popen([found, *flag, *inner], env=env, cwd=cwd)
            return
    # Headless / no GUI terminal fallback
    subprocess.Popen([agy_path] + (extra_args or []), env=env, cwd=cwd)


def launch_profile(
    profile_name: str,
    target: str = "auto",
    workspace: Optional[str] = None,
    extra_args: Optional[List[str]] = None,
) -> Dict[str, Any]:
    require_valid_profile_name(profile_name, allow_default=True)
    plat = get_platform()
    products = discover_products()
    if target == "auto":
        st = load_state()
        p_target = ((st.get("profiles_meta") or {}).get(profile_name) or {}).get("default_target")
        if p_target and p_target != "auto" and products.get(p_target, {}).get("installed"):
            target = p_target
        elif products["ide"]["installed"]:
            target = "ide"
        elif products["app"]["installed"]:
            target = "app"
        elif products["cli"]["installed"]:
            target = "cli"
        else:
            raise RuntimeError("No Antigravity binary (App, IDE, or agy CLI) found on this machine.")

    prod = products.get(target)
    if not prod or not prod["installed"] or not prod["path"]:
        raise RuntimeError(f"Requested product '{target}' is not installed on this machine.")

    is_def = is_default_profile(profile_name)
    pdir = get_profile_dir(profile_name)
    if not is_def and not pdir.exists():
        raise FileNotFoundError(f"Profile '{profile_name}' does not exist.")

    if not is_def:
        _ensure_os_profile_layout(pdir)
        ensure_auth_isolation(profile_name)

    env = build_profile_env(profile_name)

    if target == "cli":
        agy_path = prod["path"]
        if plat == "windows":
            cmd_parts = [f"& {_ps_quote(agy_path)}"]
            if workspace:
                cmd_parts.extend(["--add-dir", _ps_quote(workspace)])
            if extra_args:
                cmd_parts.extend(_ps_quote(a) for a in extra_args)
            subprocess.Popen(
                ["powershell", "-NoExit", "-Command", " ".join(cmd_parts)],
                env=env,
                cwd=workspace if workspace and Path(workspace).exists() else None,
                creationflags=subprocess.CREATE_NEW_CONSOLE,
            )
        else:
            _launch_posix_terminal(agy_path, env, workspace, extra_args)
        return {"ok": True, "profile": profile_name, "target": "cli", "binary": agy_path}

    exe_path = prod["path"]
    forward_args: List[str] = []

    if not is_def:
        user_data_dir = get_profile_user_data_dir(profile_name, target)
        ext_dir = pdir / (".antigravity-ide" if target == "ide" else ".antigravity") / "extensions"
        user_data_dir.mkdir(parents=True, exist_ok=True)
        ext_dir.mkdir(parents=True, exist_ok=True)
        forward_args.extend(["--user-data-dir", str(user_data_dir), "--extensions-dir", str(ext_dir)])

    if workspace and Path(workspace).exists():
        forward_args.append(workspace)
    if env.get("HTTPS_PROXY"):
        pu = urllib.parse.urlparse(env["HTTPS_PROXY"])
        safe_px = f"{pu.scheme}://{pu.hostname}:{pu.port}" if pu.hostname and pu.port else env["HTTPS_PROXY"]
        forward_args.append(f"--proxy-server={safe_px}")
    if extra_args:
        forward_args.extend(extra_args)

    if plat == "darwin" and exe_path.endswith(".app"):
        subprocess.Popen(["open", "-n", exe_path, "--args", *forward_args], env=env)
    else:
        subprocess.Popen([exe_path, *forward_args], env=env)

    invalidate_process_cache()
    return {"ok": True, "profile": profile_name, "target": target, "binary": exe_path}


def list_templates() -> List[Dict[str, str]]:
    tdir = get_templates_dir()
    if not tdir.exists():
        return []
    return [{"name": p.name, "path": str(p)} for p in sorted(tdir.iterdir()) if p.is_dir()]


def save_template(profile_name: str, template_name: str) -> Dict[str, Any]:
    if not validate_profile_name(template_name):
        raise ValueError("Invalid template name.")
    if is_default_profile(profile_name):
        raise ValueError("Create a custom profile first before saving as a template.")
    require_valid_profile_name(profile_name, allow_default=False)
    pdir = get_profile_dir(profile_name)
    if not pdir.exists():
        raise FileNotFoundError(f"Profile '{profile_name}' not found.")
    tdir = get_templates_dir()
    tdir.mkdir(parents=True, exist_ok=True)
    dst = tdir / template_name
    if dst.exists():
        _unlink_reparse_points(dst)
        shutil.rmtree(dst)
    shutil.copytree(pdir, dst, symlinks=True)
    return {"ok": True, "template": template_name}


def delete_template(template_name: str) -> Dict[str, Any]:
    if not validate_profile_name(template_name):
        raise ValueError("Invalid template name.")
    tpl_root = get_templates_dir().resolve()
    tpl = (tpl_root / template_name).resolve()
    if not tpl.is_relative_to(tpl_root) or not tpl.exists():
        raise FileNotFoundError(f"Template '{template_name}' not found.")
    _unlink_reparse_points(tpl)
    shutil.rmtree(tpl)
    return {"ok": True, "deleted": template_name}


def export_profile_zip(profile_name: str, output_zip: Path) -> Path:
    if is_default_profile(profile_name):
        raise ValueError("Cannot export Default profile directly.")
    require_valid_profile_name(profile_name, allow_default=False)
    pdir = get_profile_dir(profile_name)
    if not pdir.exists():
        raise FileNotFoundError(f"Profile '{profile_name}' not found.")
    output_zip.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        for item in pdir.rglob("*"):
            if item.is_file() and not item.is_symlink():
                zf.write(item, f"{profile_name}/{item.relative_to(pdir).as_posix()}")
    return output_zip


def import_profile_zip(archive_path: Path, custom_name: Optional[str] = None) -> Dict[str, Any]:
    if not archive_path.exists():
        raise FileNotFoundError(f"Archive not found: {archive_path}")

    with zipfile.ZipFile(archive_path, "r") as zf:
        names = zf.namelist()
        if not names:
            raise ValueError("Archive is empty.")
        top_dir = names[0].split("/")[0]
        target_name = custom_name or top_dir
        if not validate_profile_name(target_name):
            raise ValueError(f"Invalid target profile name: {target_name}")
        dest = get_base_dir() / target_name
        if dest.exists():
            raise FileExistsError(f"Profile '{target_name}' already exists.")
        dest.mkdir(parents=True, exist_ok=True)
        for member in names:
            if member.endswith("/"):
                continue
            parts = member.split("/", 1)
            rel = parts[1] if len(parts) > 1 and parts[0] == top_dir else member
            out = (dest / rel).resolve()
            if not out.is_relative_to(dest.resolve()):
                continue
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(zf.read(member))

    ensure_auth_isolation(target_name)
    return {"ok": True, "imported_as": target_name, "path": str(get_base_dir() / target_name)}


def _parse_file_uri_to_path(uri: str) -> str:
    raw = urllib.parse.unquote(uri[7:])  # strip 'file://'
    if get_platform() == "windows":
        return raw.lstrip("/").replace("/", "\\")
    return raw


def list_recent_workspaces() -> List[str]:
    found = []
    seen = set()
    candidates = [
        get_default_user_data_dir("app") / "User" / "globalStorage" / "storage.json",
        get_default_user_data_dir("ide") / "User" / "globalStorage" / "storage.json",
    ]
    for pname in list_profile_names(include_default=False):
        candidates.append(get_profile_user_data_dir(pname, "app") / "User" / "globalStorage" / "storage.json")
        candidates.append(get_profile_user_data_dir(pname, "ide") / "User" / "globalStorage" / "storage.json")

    for sf in candidates:
        if not sf.exists():
            continue
        try:
            obj = json.loads(sf.read_text(encoding="utf-8", errors="ignore"))
            entries = ((obj.get("openedPathsList") or {}).get("entries") or [])
            for ent in entries:
                uri = ent.get("folderUri") or ent.get("fileUri") or ""
                if uri.startswith("file://"):
                    raw_path = _parse_file_uri_to_path(uri)
                    norm = raw_path.lower()
                    if norm not in seen and Path(raw_path).exists():
                        seen.add(norm)
                        found.append(raw_path)
        except Exception:
            continue
    return found[:30]


def get_storage_stats() -> Dict[str, Any]:
    profiles = []
    for name in list_profile_names(include_default=False):
        pdir = get_profile_dir(name)
        sz = get_folder_size_bytes(pdir)
        profiles.append({"name": name, "size_bytes": sz, "size_formatted": format_size(sz)})
    profiles.sort(key=lambda x: x["size_bytes"], reverse=True)

    templates = []
    tdir = get_templates_dir()
    if tdir.exists():
        for t in sorted(tdir.iterdir()):
            if t.is_dir():
                sz = get_folder_size_bytes(t)
                templates.append({"name": t.name, "size_bytes": sz, "size_formatted": format_size(sz)})
    return {"profiles": profiles, "templates": templates}


def run_doctor() -> Dict[str, Any]:
    products = discover_products()
    real_home = get_real_home()
    base_dir = get_base_dir()
    checks = [
        {"name": f"Platform ({get_platform()})", "ok": True, "detail": f"Home: {real_home}"},
        {"name": "Profiles Base Dir", "ok": True, "detail": str(base_dir)},
        {"name": "Antigravity App", "ok": bool(products["app"]["installed"]), "detail": products["app"]["path"] or "Not installed"},
        {"name": "Antigravity IDE", "ok": bool(products["ide"]["installed"]), "detail": products["ide"]["path"] or "Not installed"},
        {"name": "Antigravity CLI (agy)", "ok": bool(products["cli"]["installed"]), "detail": products["cli"]["path"] or "Not installed"},
        {"name": "Default Extensions Dir", "ok": get_default_extensions_dir("ide").exists() or get_default_extensions_dir("app").exists(), "detail": str(get_default_extensions_dir("ide"))},
    ]
    return {"ok": True, "checks": checks}


def install_extension_and_mcp(install_ext: bool = True, register_mcp: bool = True) -> Dict[str, Any]:
    ext_src = ROOT_DIR / "ide-extension"
    mcp_src = ROOT_DIR / "mcp_server.py"
    py_exe = "python" if get_platform() == "windows" else "python3"
    installed_ext_paths: List[str] = []
    registered_mcp_paths: List[str] = []

    if install_ext and ext_src.exists():
        targets = [
            get_real_home() / ".antigravity-ide" / "extensions" / "antigravity-wing-switcher",
            get_real_home() / ".antigravity" / "extensions" / "antigravity-wing-switcher",
        ]
        for pname in list_profile_names(include_default=False):
            pdir = get_profile_dir(pname)
            if not (pdir / ".auth-only").exists():
                targets.append(pdir / ".antigravity-ide" / "extensions" / "antigravity-wing-switcher")
                targets.append(pdir / ".antigravity" / "extensions" / "antigravity-wing-switcher")
        for dst in targets:
            try:
                if dst.parent.is_symlink():
                    continue
                if dst.exists():
                    shutil.rmtree(dst)
                shutil.copytree(ext_src, dst)
                installed_ext_paths.append(str(dst))
            except OSError:
                pass

    if register_mcp and mcp_src.exists():
        mcp_targets = [get_real_home() / ".gemini" / "config" / "mcp_config.json"]
        for pname in list_profile_names(include_default=False):
            mcp_targets.append(get_profile_dir(pname) / ".gemini" / "config" / "mcp_config.json")
        for cfg_path in mcp_targets:
            try:
                cfg_path.parent.mkdir(parents=True, exist_ok=True)
                obj = {}
                if cfg_path.exists():
                    try:
                        obj = json.loads(cfg_path.read_text(encoding="utf-8"))
                    except Exception:
                        obj = {}
                servers = obj.setdefault("mcpServers", {})
                servers["antigravity-wing"] = {
                    "command": py_exe,
                    "args": [str(mcp_src)],
                }
                cfg_path.write_text(json.dumps(obj, indent=2), encoding="utf-8")
                registered_mcp_paths.append(str(cfg_path))
            except OSError:
                pass

    return {
        "ok": True,
        "installed_extensions": installed_ext_paths,
        "registered_mcp_configs": registered_mcp_paths,
    }


def get_completion_script(shell_type: Optional[str] = None) -> str:
    if not shell_type:
        shell_type = "powershell" if get_platform() == "windows" else "bash"
    wing_py = str(ROOT_DIR / "wing.py")
    cmds = "server tray products network doctor stats status quota refresh-due switch launch new rename clone delete restore export import login convo install-integrations completion tunnels version"
    if shell_type == "powershell":
        return (
            f"# Add to your PowerShell $PROFILE:\n"
            f"function wing {{ python \"{wing_py}\" @args }}\n"
            "Register-ArgumentCompleter -Native -CommandName wing -ScriptBlock {\n"
            "  param($wordToComplete, $commandAst, $cursorPosition)\n"
            f"  @({', '.join(repr(c) for c in cmds.split())}) |\n"
            "    Where-Object { $_ -like \"$wordToComplete*\" } | ForEach-Object { [System.Management.Automation.CompletionResult]::new($_, $_, 'ParameterValue', $_) }\n"
            "}"
        )
    if shell_type == "zsh":
        return (
            f"# Add to ~/.zshrc:\n"
            f"alias wing='python3 {shlex.quote(wing_py)}'\n"
            f"_wing_complete() {{ compadd {cmds}; }}\n"
            "compdef _wing_complete wing\n"
        )
    return (
        f"# Add to ~/.bashrc:\n"
        f"alias wing='python3 {shlex.quote(wing_py)}'\n"
        f"complete -W \"{cmds}\" wing\n"
    )
