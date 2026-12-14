"""Cross-process file-locked persistent state store for Antigravity Wing."""

from __future__ import annotations

import contextlib
import json
import os
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, Iterator

from .paths import get_wing_data_dir

_THREAD_LOCK = threading.RLock()
_LISTENER_LOCK = threading.Lock()
_STATE_LISTENERS: list[Callable[[], None]] = []


def register_state_listener(cb: Callable[[], None]) -> None:
    with _LISTENER_LOCK:
        if cb not in _STATE_LISTENERS:
            _STATE_LISTENERS.append(cb)


def unregister_state_listener(cb: Callable[[], None]) -> None:
    with _LISTENER_LOCK:
        if cb in _STATE_LISTENERS:
            _STATE_LISTENERS.remove(cb)


def _notify_listeners() -> None:
    with _LISTENER_LOCK:
        listeners = list(_STATE_LISTENERS)
    for cb in listeners:
        try:
            cb()
        except Exception:
            pass


def _default_state() -> Dict[str, Any]:
    return {
        "strategy": "best-quota",  # round-robin | best-quota | earliest-reset
        "round_robin_index": 0,
        "last_active_profile": None,
        "default_target": "auto",  # auto | app | ide | cli
        "routing_policy": {
            "threshold_percent": 5.0,
            "pool_mode": "any",  # any | all
            "selected_pools": [],  # empty = evaluate all discovered groups
            "max_cache_age_seconds": 1800,
            "auto_refresh_minutes": 15,
            "close_source_on_switch": False,
            "notify_low_quota": True,
        },
        "ui_prefs": {
            "language": "en",  # en | fa | ru
            "view_mode": "grid",  # grid | compact
        },
        "updater": {
            "wing_repo": "ark4ng3l/antigravity-wing",  # auto-detected from git origin if changed
            "tracked_repos": [
                "saur8bh/multigravityide-pro",
                "lbjlaq/Antigravity-Manager",
                "Draculabo/AntigravityManager",
                "erennyuksell/ag-multi-account-switchboard",
                "zcop/agy-cli-manager",
                "ZhangNy301/agy-switch",
                "decolua/9router",
            ],
            "cache": {},
        },
        "tunnels": [],
        "default_tunnel_id": None,
        "profiles_meta": {},   # name -> {label, color, group, tags, priority, enabled_in_rotation, default_target, cooldown_until, proxy_url, tunnel_id, notes}
        "quota_cache": {},     # name -> {fetched_at, status, error, groups, summary}
        "quota_history": {},   # name -> [{ts, five_hour_percent, weekly_percent}]
        "workspace_bindings": {},
        "switch_history": [],
    }


def _state_file() -> Path:
    d = get_wing_data_dir()
    d.mkdir(parents=True, exist_ok=True)
    return d / "state.json"


def _lock_file() -> Path:
    d = get_wing_data_dir()
    d.mkdir(parents=True, exist_ok=True)
    return d / "state.lock"


@contextlib.contextmanager
def _cross_process_lock() -> Iterator[None]:
    with _THREAD_LOCK:
        lf = _lock_file()
        fh = open(lf, "a+", encoding="utf-8")
        try:
            if os.name == "nt":
                import msvcrt
                for _ in range(80):
                    try:
                        msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
                        break
                    except OSError:
                        time.sleep(0.05)
                else:
                    msvcrt.locking(fh.fileno(), msvcrt.LK_LOCK, 1)
            else:
                import fcntl
                fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
            yield
        finally:
            try:
                if os.name == "nt":
                    import msvcrt
                    fh.seek(0)
                    msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
            except OSError:
                pass
            fh.close()


def _deep_merge_defaults(base: Dict[str, Any], raw: Dict[str, Any]) -> Dict[str, Any]:
    for k, v in raw.items():
        if k in base and isinstance(base[k], dict) and isinstance(v, dict) and k in ("routing_policy", "ui_prefs", "updater"):
            base[k].update(v)
        else:
            base[k] = v
    return base


def load_state() -> Dict[str, Any]:
    with _cross_process_lock():
        fp = _state_file()
        base = _default_state()
        if not fp.exists():
            return base
        try:
            raw = json.loads(fp.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                return _deep_merge_defaults(base, raw)
        except Exception:
            pass
        return base


def save_state(state: Dict[str, Any]) -> None:
    with _cross_process_lock():
        fp = _state_file()
        tmp = fp.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")
        tmp.replace(fp)
    _notify_listeners()


def update_state(mutator) -> Dict[str, Any]:
    with _cross_process_lock():
        fp = _state_file()
        base = _default_state()
        if fp.exists():
            try:
                raw = json.loads(fp.read_text(encoding="utf-8"))
                if isinstance(raw, dict):
                    base = _deep_merge_defaults(base, raw)
            except Exception:
                pass
        mutator(base)
        tmp = fp.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(base, indent=2, ensure_ascii=False), encoding="utf-8")
        tmp.replace(fp)
    _notify_listeners()
    return base


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
