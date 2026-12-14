"""Cross-platform path and Antigravity product discovery utilities (Windows, macOS, Linux)."""

from __future__ import annotations

import os
import re
import shutil
import sys
import time
from pathlib import Path
from typing import Dict, Optional

_PRODUCTS_CACHE: Dict[str, object] = {"ts": 0.0, "key": None, "val": None}


def get_platform() -> str:
    """Return normalized OS platform: 'windows', 'darwin', or 'linux'."""
    override = (os.environ.get("ANTIGRAVITY_WING_PLATFORM") or os.environ.get("MULTIGRAVITY_PLATFORM") or "").strip().lower()
    if override in ("windows", "win32"):
        return "windows"
    if override in ("darwin", "macos", "mac", "osx"):
        return "darwin"
    if override == "linux":
        return "linux"
    if sys.platform.startswith("win"):
        return "windows"
    if sys.platform == "darwin":
        return "darwin"
    return "linux"


def get_real_home() -> Path:
    """Return the real OS user home directory, bypassing profile overrides."""
    explicit = os.environ.get("ANTIGRAVITY_WING_REAL_HOME") or os.environ.get("MULTIGRAVITY_REAL_HOME") or os.environ.get("REAL_HOME")
    if explicit and Path(explicit).exists():
        return Path(explicit)

    env_home = os.environ.get("USERPROFILE") if get_platform() == "windows" else os.environ.get("HOME")
    current = Path(env_home or os.path.expanduser("~"))

    parts = current.parts
    for idx, part in enumerate(parts):
        if part.lower() == "antigravityprofiles" and idx > 0:
            candidate = Path(*parts[:idx])
            if candidate.exists():
                return candidate

    if get_platform() == "windows":
        hd = os.environ.get("HOMEDRIVE")
        hp = os.environ.get("HOMEPATH")
        if hd and hp:
            cand = Path(f"{hd}{hp}")
            if cand.exists() and "antigravityprofiles" not in str(cand).lower():
                return cand

    return current


def get_base_dir() -> Path:
    override = os.environ.get("ANTIGRAVITY_WING_HOME") or os.environ.get("MULTIGRAVITY_HOME")
    if override:
        return Path(override)
    return get_real_home() / "AntigravityProfiles"


def get_templates_dir() -> Path:
    return get_base_dir() / ".templates"


def get_wing_data_dir() -> Path:
    override = os.environ.get("ANTIGRAVITY_WING_DIR") or os.environ.get("MULTIGRAVITY_STUDIO_DIR")
    if override:
        return Path(override)
    return get_real_home() / ".antigravity-wing"


def get_recovery_dir() -> Path:
    return get_wing_data_dir() / "removed-accounts"


def get_handoffs_dir() -> Path:
    return get_wing_data_dir() / "handoffs"


def validate_profile_name(name: str) -> bool:
    return bool(name and re.match(r"^[a-zA-Z0-9][a-zA-Z0-9-]*$", name))


def require_valid_profile_name(name: str, allow_default: bool = True) -> str:
    """Validate a profile name to prevent path traversal into parent directories."""
    if allow_default and is_default_profile(name):
        return name
    if not validate_profile_name(name):
        raise ValueError(f"Invalid profile name: {name!r}")
    return name


def _first_existing(candidates: list[Path], require_exec: bool = False) -> Optional[Path]:
    for c in candidates:
        try:
            if not c.exists():
                continue
            if require_exec and c.is_file() and get_platform() != "windows" and not os.access(c, os.X_OK):
                continue
            return c
        except OSError:
            continue
    return None


def discover_products(use_cache: bool = True) -> Dict[str, Dict[str, Optional[str]]]:
    """Detect installed Antigravity surfaces across Windows, macOS, and Linux distros."""
    plat = get_platform()
    real_home = get_real_home()
    cache_key = (plat, str(real_home), os.environ.get("PATH", ""), os.environ.get("LOCALAPPDATA", ""))
    if use_cache and _PRODUCTS_CACHE["key"] == cache_key and (time.monotonic() - float(_PRODUCTS_CACHE["ts"])) < 15.0:
        cached = _PRODUCTS_CACHE["val"]
        if isinstance(cached, dict):
            return {k: dict(v) for k, v in cached.items()}

    app_path: Optional[Path] = None
    ide_path: Optional[Path] = None
    cli_path: Optional[Path] = None

    if plat == "windows":
        local_programs = real_home / "AppData" / "Local" / "Programs"
        sys_local_programs = Path(os.environ["LOCALAPPDATA"]) / "Programs" if os.environ.get("LOCALAPPDATA") else local_programs
        prog_files = Path(os.environ.get("ProgramFiles", r"C:\Program Files"))
        prog_files_x86 = Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"))

        app_path = _first_existing([
            local_programs / "antigravity" / "Antigravity.exe",
            local_programs / "Antigravity" / "Antigravity.exe",
            sys_local_programs / "antigravity" / "Antigravity.exe",
            sys_local_programs / "Antigravity" / "Antigravity.exe",
            prog_files / "Antigravity" / "Antigravity.exe",
            prog_files_x86 / "Antigravity" / "Antigravity.exe",
        ]) or (Path(w) if (w := shutil.which("antigravity.exe") or shutil.which("antigravity")) else None)

        ide_path = _first_existing([
            local_programs / "Antigravity IDE" / "Antigravity IDE.exe",
            sys_local_programs / "Antigravity IDE" / "Antigravity IDE.exe",
            prog_files / "Antigravity IDE" / "Antigravity IDE.exe",
            prog_files_x86 / "Antigravity IDE" / "Antigravity IDE.exe",
        ])
        if not ide_path:
            w_ide = shutil.which("antigravity-ide.exe") or shutil.which("antigravity-ide.cmd")
            if w_ide:
                p = Path(w_ide)
                parent_exe = p.parent.parent / "Antigravity IDE.exe"
                ide_path = parent_exe if parent_exe.exists() else p

        cli_path = _first_existing([
            real_home / ".gemini" / "bin" / "agy.exe",
            real_home / "AppData" / "Roaming" / "npm" / "agy.exe",
        ]) or (Path(w) if (w := shutil.which("agy.exe") or shutil.which("agy")) else None)

    elif plat == "darwin":
        app_path = _first_existing([
            Path("/Applications/Antigravity.app"),
            real_home / "Applications" / "Antigravity.app",
        ]) or (Path(w) if (w := shutil.which("antigravity")) else None)

        ide_path = _first_existing([
            Path("/Applications/Antigravity IDE.app"),
            real_home / "Applications" / "Antigravity IDE.app",
            Path("/Applications/Antigravity-IDE.app"),
            real_home / "Applications" / "Antigravity-IDE.app",
        ]) or (Path(w) if (w := shutil.which("antigravity-ide")) else None)

        cli_path = _first_existing([
            real_home / ".gemini" / "bin" / "agy",
            Path("/opt/homebrew/bin/agy"),
            Path("/usr/local/bin/agy"),
            real_home / ".local" / "bin" / "agy",
            real_home / ".npm-global" / "bin" / "agy",
        ], require_exec=True) or (Path(w) if (w := shutil.which("agy")) else None)

    else:  # linux (Debian/Ubuntu, Fedora/RHEL, Arch, AppImage, Snap, Brew)
        app_path = _first_existing([
            Path("/usr/bin/antigravity"),
            Path("/usr/local/bin/antigravity"),
            Path("/usr/share/antigravity/antigravity"),
            Path("/opt/Antigravity/antigravity"),
            Path("/opt/antigravity/antigravity"),
            real_home / ".local" / "bin" / "antigravity",
            real_home / "Applications" / "Antigravity.AppImage",
            Path("/snap/bin/antigravity"),
        ], require_exec=True) or (Path(w) if (w := shutil.which("antigravity")) else None)

        ide_path = _first_existing([
            Path("/usr/bin/antigravity-ide"),
            Path("/usr/local/bin/antigravity-ide"),
            Path("/usr/share/antigravity-ide/antigravity-ide"),
            Path("/opt/Antigravity IDE/antigravity-ide"),
            Path("/opt/antigravity-ide/antigravity-ide"),
            real_home / ".local" / "bin" / "antigravity-ide",
            real_home / "Applications" / "Antigravity-IDE.AppImage",
            real_home / "Applications" / "Antigravity IDE.AppImage",
        ], require_exec=True) or (Path(w) if (w := shutil.which("antigravity-ide")) else None)

        cli_path = _first_existing([
            real_home / ".gemini" / "bin" / "agy",
            Path("/usr/local/bin/agy"),
            Path("/usr/bin/agy"),
            real_home / ".local" / "bin" / "agy",
            real_home / ".npm-global" / "bin" / "agy",
            Path("/home/linuxbrew/.linuxbrew/bin/agy"),
        ], require_exec=True) or (Path(w) if (w := shutil.which("agy")) else None)

    res = {
        "app": {
            "id": "app",
            "label": "Antigravity App",
            "installed": bool(app_path),
            "path": str(app_path) if app_path else None,
        },
        "ide": {
            "id": "ide",
            "label": "Antigravity IDE",
            "installed": bool(ide_path),
            "path": str(ide_path) if ide_path else None,
        },
        "cli": {
            "id": "cli",
            "label": "Antigravity CLI (agy)",
            "installed": bool(cli_path),
            "path": str(cli_path) if cli_path else None,
        },
    }
    _PRODUCTS_CACHE.update({"ts": time.monotonic(), "key": cache_key, "val": res})
    return {k: dict(v) for k, v in res.items()}


def _config_root_for_home(home_dir: Path) -> Path:
    plat = get_platform()
    if plat == "windows":
        return home_dir / "AppData" / "Roaming"
    if plat == "darwin":
        return home_dir / "Library" / "Application Support"
    return home_dir / ".config"


def get_default_user_data_dir(surface: str = "ide") -> Path:
    real_home = get_real_home()
    if get_platform() == "linux" and os.environ.get("XDG_CONFIG_HOME") and "antigravityprofiles" not in os.environ["XDG_CONFIG_HOME"].lower():
        cfg_root = Path(os.environ["XDG_CONFIG_HOME"])
    else:
        cfg_root = _config_root_for_home(real_home)

    if surface == "app":
        return cfg_root / "Antigravity"
    if (cfg_root / "Antigravity IDE").exists():
        return cfg_root / "Antigravity IDE"
    if (cfg_root / "Antigravity").exists():
        return cfg_root / "Antigravity"
    return cfg_root / "Antigravity IDE"


def get_profile_user_data_dir(profile_name: str, surface: str = "ide") -> Path:
    if is_default_profile(profile_name):
        return get_default_user_data_dir(surface)
    pdir = get_profile_dir(profile_name)
    cfg_root = _config_root_for_home(pdir)
    folder = "Antigravity" if surface == "app" else "Antigravity IDE"
    return cfg_root / folder


def get_default_extensions_dir(surface: str = "ide") -> Path:
    real_home = get_real_home()
    if surface == "app":
        return real_home / ".antigravity" / "extensions"
    if (real_home / ".antigravity-ide" / "extensions").exists():
        return real_home / ".antigravity-ide" / "extensions"
    if (real_home / ".antigravity" / "extensions").exists():
        return real_home / ".antigravity" / "extensions"
    return real_home / ".antigravity-ide" / "extensions"


def get_profile_dir(profile_name: str) -> Path:
    if is_default_profile(profile_name):
        return get_real_home()
    return get_base_dir() / profile_name


def is_default_profile(profile_name: str) -> bool:
    return profile_name.lower() in ("default", "default (main system)")
