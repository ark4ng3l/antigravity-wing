"""Quota fetching, normalization, burn-rate prediction, due-refresh, and caching."""

from __future__ import annotations

import json
import os
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from .auth import TOKEN_FILENAMES, build_profile_env, ensure_auth_isolation, get_agy_binary, get_profile_email
from .paths import get_profile_dir
from .state import load_state, update_state, utc_now_iso


def _parse_iso_dt(ts: Optional[str]) -> Optional[datetime]:
    if not ts:
        return None
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except Exception:
        return None


def _parse_iso_seconds_left(reset_time: Optional[str]) -> Optional[int]:
    dt = _parse_iso_dt(reset_time)
    if not dt:
        return None
    delta = (dt - datetime.now(timezone.utc)).total_seconds()
    return max(0, int(delta))


def normalize_usage_payload(raw_json: Dict[str, Any]) -> Dict[str, Any]:
    """Normalize `agy usage --json` into all model groups, 5h/weekly summary, and pool map."""
    cmd_data = (raw_json.get("command") or {}).get("data") or {}
    groups = cmd_data.get("groups") or []

    normalized_groups: List[Dict[str, Any]] = []
    pools_map: Dict[str, Dict[str, Any]] = {}
    min_5h: Optional[float] = None
    min_weekly: Optional[float] = None
    earliest_5h_reset: Optional[str] = None
    earliest_weekly_reset: Optional[str] = None

    for grp in groups:
        g_name = grp.get("name") or "Models"
        buckets_out = []
        g_5h: Optional[float] = None
        g_wk: Optional[float] = None
        g_5h_reset: Optional[str] = None
        g_wk_reset: Optional[str] = None

        for b in grp.get("buckets") or []:
            win = (b.get("window") or "").lower()
            frac = b.get("remaining_fraction")
            pct = round(float(frac) * 100.0, 1) if isinstance(frac, (int, float)) else None
            r_time = b.get("reset_time")
            buckets_out.append({
                "id": b.get("id"),
                "name": b.get("name"),
                "window": win,
                "remaining_fraction": frac,
                "remaining_percent": pct,
                "reset_time": r_time,
                "seconds_until_reset": _parse_iso_seconds_left(r_time),
                "description": b.get("description") or "",
            })
            if pct is not None:
                if win == "5h":
                    g_5h = pct if g_5h is None else min(g_5h, pct)
                    g_5h_reset = r_time or g_5h_reset
                    min_5h = pct if min_5h is None else min(min_5h, pct)
                    if r_time and (earliest_5h_reset is None or r_time < earliest_5h_reset):
                        earliest_5h_reset = r_time
                elif win == "weekly":
                    g_wk = pct if g_wk is None else min(g_wk, pct)
                    g_wk_reset = r_time or g_wk_reset
                    min_weekly = pct if min_weekly is None else min(min_weekly, pct)
                    if r_time and (earliest_weekly_reset is None or r_time < earliest_weekly_reset):
                        earliest_weekly_reset = r_time

        normalized_groups.append({
            "name": g_name,
            "description": grp.get("description") or "",
            "buckets": buckets_out,
        })
        pools_map[g_name] = {
            "five_hour_percent": g_5h,
            "weekly_percent": g_wk,
            "five_hour_reset": g_5h_reset,
            "weekly_reset": g_wk_reset,
        }

    return {
        "groups": normalized_groups,
        "pools": pools_map,
        "summary": {
            "five_hour_percent": min_5h,
            "weekly_percent": min_weekly,
            "five_hour_reset": earliest_5h_reset,
            "weekly_reset": earliest_weekly_reset,
        },
    }


def _estimate_burn_minutes(history: List[Dict[str, Any]], current_5h: Optional[float]) -> Optional[int]:
    if current_5h is None or current_5h <= 0 or len(history) < 2:
        return None
    # Compare against the oldest recent sample within last 3 hours where quota was higher
    now_dt = datetime.now(timezone.utc)
    for item in reversed(history[:-1]):
        prev_pct = item.get("five_hour_percent")
        prev_dt = _parse_iso_dt(item.get("ts"))
        if prev_pct is None or not prev_dt:
            continue
        elapsed_min = (now_dt - prev_dt).total_seconds() / 60.0
        if 1.0 <= elapsed_min <= 180.0 and prev_pct > current_5h:
            rate_per_min = (prev_pct - current_5h) / elapsed_min
            if rate_per_min > 0.01:
                return int(round(current_5h / rate_per_min))
    return None


def fetch_profile_quota(profile_name: str, timeout: int = 30) -> Dict[str, Any]:
    """Run `agy.exe usage --json` in the profile's isolated environment and update cache + history."""
    ensure_auth_isolation(profile_name)
    agy = get_agy_binary(profile_name)
    if not agy:
        entry = {
            "fetched_at": utc_now_iso(),
            "status": "error",
            "error": "agy.exe not found",
            "groups": [],
            "pools": {},
            "summary": {},
        }
        update_state(lambda s: s["quota_cache"].__setitem__(profile_name, entry))
        return entry

    env = build_profile_env(profile_name)
    flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
    try:
        proc = subprocess.run(
            [agy, "usage", "--json"],
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout,
            creationflags=flags,
        )
        stdout = (proc.stdout or "").strip()
        stderr = (proc.stderr or "").strip()

        if proc.returncode != 0:
            msg = stderr or stdout or f"exit code {proc.returncode}"
            status = "not_signed_in" if "sign in" in msg.lower() else "error"
            entry = {
                "fetched_at": utc_now_iso(),
                "status": status,
                "error": msg,
                "groups": [],
                "pools": {},
                "summary": {},
            }
        else:
            parsed = None
            for line in reversed(stdout.splitlines()):
                line = line.strip()
                if line.startswith("{") and line.endswith("}"):
                    parsed = json.loads(line)
                    break
            if not parsed:
                parsed = json.loads(stdout)
            norm = normalize_usage_payload(parsed)
            now_iso = utc_now_iso()
            entry = {
                "fetched_at": now_iso,
                "status": "ok",
                "error": None,
                **norm,
            }
    except subprocess.TimeoutExpired:
        entry = {
            "fetched_at": utc_now_iso(),
            "status": "timeout",
            "error": f"Timed out after {timeout}s",
            "groups": [],
            "pools": {},
            "summary": {},
        }
    except Exception as exc:
        entry = {
            "fetched_at": utc_now_iso(),
            "status": "error",
            "error": str(exc),
            "groups": [],
            "pools": {},
            "summary": {},
        }

    def _save(s: Dict[str, Any]) -> None:
        # Preserve last known good quota summary on transient error/timeout while flagging status
        prev = s["quota_cache"].get(profile_name)
        has_prev_data = bool(prev and (prev.get("status") == "ok" or prev.get("stale_from_error")) and (prev.get("groups") or prev.get("summary")))
        if entry["status"] in ("timeout", "error") and has_prev_data:
            entry["groups"] = prev.get("groups", [])
            entry["pools"] = prev.get("pools", {})
            entry["summary"] = prev.get("summary", {})
            entry["stale_from_error"] = True
            entry["last_ok_at"] = prev.get("last_ok_at") or prev.get("fetched_at")

        s["quota_cache"][profile_name] = entry
        if entry["status"] == "ok":
            hist = s.setdefault("quota_history", {}).setdefault(profile_name, [])
            sm = entry.get("summary") or {}
            hist.append({
                "ts": entry["fetched_at"],
                "five_hour_percent": sm.get("five_hour_percent"),
                "weekly_percent": sm.get("weekly_percent"),
            })
            s["quota_history"][profile_name] = hist[-25:]
            burn_min = _estimate_burn_minutes(s["quota_history"][profile_name], sm.get("five_hour_percent"))
            entry["summary"]["estimated_minutes_left"] = burn_min

            # Auto-manage cooldown based on routing policy threshold
            threshold = float((s.get("routing_policy") or {}).get("threshold_percent", 5.0))
            meta = s.setdefault("profiles_meta", {}).setdefault(profile_name, {})
            h5 = sm.get("five_hour_percent")
            wk = sm.get("weekly_percent")
            if (h5 is not None and h5 <= threshold) or (wk is not None and wk <= threshold):
                reset_target = sm.get("five_hour_reset") if (h5 is not None and h5 <= threshold) else sm.get("weekly_reset")
                if reset_target:
                    meta["cooldown_until"] = reset_target
            elif meta.get("cooldown_until"):
                cd_dt = _parse_iso_dt(meta.get("cooldown_until"))
                if cd_dt and cd_dt <= datetime.now(timezone.utc):
                    meta["cooldown_until"] = None

    update_state(_save)
    return entry


def _has_profile_credentials(profile_name: str) -> bool:
    """Return True if a profile appears to have local auth tokens or email identity."""
    if get_profile_email(profile_name):
        return True
    gemini_dir = get_profile_dir(profile_name) / ".gemini"
    return any((gemini_dir / fn).exists() for fn in TOKEN_FILENAMES)


def is_quota_due(
    profile_name: str,
    max_cache_age_seconds: Optional[int] = None,
    skip_disabled: bool = False,
    skip_unsigned: bool = False,
) -> bool:
    """Return True if quota cache is missing, stale, or a reset_time has already elapsed."""
    state = load_state()
    if skip_disabled:
        meta = (state.get("profiles_meta") or {}).get(profile_name) or {}
        if meta.get("enabled_in_rotation") is False:
            return False
    if max_cache_age_seconds is None:
        max_cache_age_seconds = int((state.get("routing_policy") or {}).get("max_cache_age_seconds", 1800))
    entry = (state.get("quota_cache") or {}).get(profile_name)
    if skip_unsigned:
        if entry and entry.get("status") == "not_signed_in":
            return False
        if not entry and not _has_profile_credentials(profile_name):
            return False
    if not entry or entry.get("status") not in ("ok",):
        return True

    fetched_dt = _parse_iso_dt(entry.get("fetched_at"))
    if not fetched_dt:
        return True
    age_s = (datetime.now(timezone.utc) - fetched_dt).total_seconds()
    if age_s >= max_cache_age_seconds:
        return True

    sm = entry.get("summary") or {}
    for key in ("five_hour_reset", "weekly_reset"):
        rt = _parse_iso_dt(sm.get(key))
        if rt and rt <= datetime.now(timezone.utc):
            return True
    return False


def refresh_all_quotas(
    profile_names: List[str],
    max_workers: int = 2,
    stagger_seconds: float = 0.3,
) -> Dict[str, Dict[str, Any]]:
    results: Dict[str, Dict[str, Any]] = {}
    if not profile_names:
        return results
    with ThreadPoolExecutor(max_workers=min(max_workers, len(profile_names))) as pool:
        futs: Dict[Any, str] = {}
        for idx, name in enumerate(profile_names):
            if idx > 0 and stagger_seconds > 0:
                time.sleep(stagger_seconds)
            futs[pool.submit(fetch_profile_quota, name)] = name
        for fut, name in futs.items():
            try:
                results[name] = fut.result()
            except Exception as exc:
                results[name] = {"status": "error", "error": str(exc), "groups": [], "pools": {}, "summary": {}}
    return results


def refresh_due_quotas(
    profile_names: List[str],
    max_workers: int = 2,
    skip_disabled: bool = True,
    skip_unsigned: bool = False,
    stagger_seconds: float = 0.3,
) -> Dict[str, Any]:
    due = [
        name
        for name in profile_names
        if is_quota_due(name, skip_disabled=skip_disabled, skip_unsigned=skip_unsigned)
    ]
    refreshed = (
        refresh_all_quotas(due, max_workers=max_workers, stagger_seconds=stagger_seconds)
        if due
        else {}
    )
    return {"checked": len(profile_names), "refreshed_profiles": due, "results": refreshed}


def get_cached_quota(profile_name: str, state: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    state = state if state is not None else load_state()
    entry = (state.get("quota_cache") or {}).get(profile_name)
    if not entry:
        return {"status": "unknown", "fetched_at": None, "groups": [], "pools": {}, "summary": {}, "is_due": True}
    copy_entry = json.loads(json.dumps(entry))
    for grp in copy_entry.get("groups", []):
        for b in grp.get("buckets", []):
            b["seconds_until_reset"] = _parse_iso_seconds_left(b.get("reset_time"))
    max_age = int((state.get("routing_policy") or {}).get("max_cache_age_seconds", 1800))
    fetched_dt = _parse_iso_dt(copy_entry.get("fetched_at"))
    copy_entry["age_seconds"] = int((datetime.now(timezone.utc) - fetched_dt).total_seconds()) if fetched_dt else None
    copy_entry["is_due"] = (
        copy_entry.get("status") != "ok"
        or (copy_entry["age_seconds"] is not None and copy_entry["age_seconds"] >= max_age)
        or any(
            (_parse_iso_dt((copy_entry.get("summary") or {}).get(k)) or datetime.max.replace(tzinfo=timezone.utc))
            <= datetime.now(timezone.utc)
            for k in ("five_hour_reset", "weekly_reset")
        )
    )
    return copy_entry
