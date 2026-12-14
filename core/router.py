"""Pool-aware Account Router (Round-Robin, Best-Quota, Earliest-Reset), Recommendations & Diagnostics."""

from __future__ import annotations

import base64
import json
import os
import socket
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from .conversations import build_handoff_note, copy_conversation, list_conversations
from .profiles import launch_profile, list_profiles_detailed, terminate_profile_processes
from .state import load_state, update_state, utc_now_iso


def _is_in_cooldown(meta: Dict[str, Any]) -> bool:
    cd = meta.get("cooldown_until")
    if not cd:
        return False
    try:
        dt = datetime.fromisoformat(cd.replace("Z", "+00:00"))
        return dt > datetime.now(timezone.utc)
    except Exception:
        return False


def is_profile_pool_exhausted(profile: Dict[str, Any], policy: Dict[str, Any]) -> bool:
    """Evaluate ANY vs ALL pool exhaustion and enforce weekly floor (> threshold)."""
    threshold = float(policy.get("threshold_percent", 5.0))
    mode = policy.get("pool_mode", "any")
    selected = set(policy.get("selected_pools") or [])
    quota = profile.get("quota") or {}
    summary = quota.get("summary") or {}

    # Always disqualify if overall weekly quota is known and <= threshold
    wk_overall = summary.get("weekly_percent")
    if wk_overall is not None and wk_overall <= threshold:
        return True

    pools = quota.get("pools") or {}
    if not pools:
        h5 = summary.get("five_hour_percent")
        return h5 is not None and h5 <= threshold

    target_pools = {k: v for k, v in pools.items() if not selected or k in selected}
    if not target_pools:
        return False

    exhausted_flags = []
    for pval in target_pools.values():
        p5 = pval.get("five_hour_percent")
        pw = pval.get("weekly_percent")
        ex = (p5 is not None and p5 <= threshold) or (pw is not None and pw <= threshold)
        exhausted_flags.append(ex)

    return all(exhausted_flags) if mode == "all" else any(exhausted_flags)


def _score_best_quota(profile: Dict[str, Any], policy: Dict[str, Any]) -> tuple:
    summary = (profile.get("quota") or {}).get("summary") or {}
    h5 = summary.get("five_hour_percent")
    wk = summary.get("weekly_percent")
    not_exhausted = 0 if is_profile_pool_exhausted(profile, policy) else 1
    has_quota = 1 if (h5 is not None or wk is not None) else 0
    return (
        not_exhausted,
        has_quota,
        float(h5 if h5 is not None else -1.0),
        float(wk if wk is not None else -1.0),
        int(profile["meta"].get("priority", 10)),
    )


def _score_family(profile: Dict[str, Any], pattern: str, threshold: float = 5.0) -> tuple:
    pools = (profile.get("quota") or {}).get("pools") or {}
    best_5h = -1.0
    best_wk = -1.0
    for name, pval in pools.items():
        if pattern in name.lower():
            pw = pval.get("weekly_percent")
            p5 = pval.get("five_hour_percent")
            if pw is not None and pw <= threshold:
                continue
            best_5h = max(best_5h, float(p5 if p5 is not None else -1.0))
            best_wk = max(best_wk, float(pw if pw is not None else -1.0))
    return (1 if best_5h > threshold else 0, best_5h, best_wk, int(profile["meta"].get("priority", 10)))


def get_recommendations(
    profiles: Optional[List[Dict[str, Any]]] = None,
    state: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    state = state if state is not None else load_state()
    policy = state.get("routing_policy") or {}
    threshold = float(policy.get("threshold_percent", 5.0))
    profiles = profiles if profiles is not None else list_profiles_detailed(include_sizes=False, state=state)
    eligible = [
        p for p in profiles
        if p["meta"].get("enabled_in_rotation", True) and not _is_in_cooldown(p["meta"])
    ]
    if not eligible:
        return {"best_overall": None, "best_gemini": None, "best_claude": None}

    best_overall = sorted(eligible, key=lambda p: _score_best_quota(p, policy), reverse=True)[0]["name"]
    gem_sorted = sorted(eligible, key=lambda p: _score_family(p, "gemini", threshold), reverse=True)
    cl_sorted = sorted(eligible, key=lambda p: _score_family(p, "claude", threshold), reverse=True)
    return {
        "best_overall": best_overall,
        "best_gemini": gem_sorted[0]["name"] if _score_family(gem_sorted[0], "gemini", threshold)[0] else best_overall,
        "best_claude": cl_sorted[0]["name"] if _score_family(cl_sorted[0], "claude", threshold)[0] else best_overall,
    }


def _score_earliest_reset(profile: Dict[str, Any]) -> tuple:
    summary = (profile.get("quota") or {}).get("summary") or {}
    r5 = summary.get("five_hour_reset") or "9999-12-31T00:00:00Z"
    return (r5,)


def _resolve_workspace_binding(workspace: str, bindings: Dict[str, str], profiles: List[Dict[str, Any]]) -> Optional[str]:
    if not workspace or not bindings:
        return None
    raw_ws = str(Path(workspace)).rstrip("\\/")
    norm_ws = raw_ws.lower() if os.name == "nt" else raw_ws
    valid_names = {p["name"] for p in profiles if p.get("meta", {}).get("enabled_in_rotation", True)}

    bound = bindings.get(workspace) or bindings.get(raw_ws) or bindings.get(raw_ws.lower())
    if not bound:
        for k, v in bindings.items():
            kn = str(Path(k)).rstrip("\\/")
            if (kn.lower() if os.name == "nt" else kn) == norm_ws:
                bound = v
                break
    return bound if bound in valid_names else None


def pick_next_profile(
    strategy: Optional[str] = None,
    workspace: Optional[str] = None,
    exclude_profile: Optional[str] = None,
    fallback_strategy: Optional[str] = None,
) -> Dict[str, Any]:
    state = load_state()
    policy = state.get("routing_policy") or {}
    chosen_strategy = strategy or fallback_strategy or state.get("strategy", "best-quota")
    profiles = list_profiles_detailed(
        include_sizes=False,
        state=state,
        include_processes=False,
        include_convo_count=False,
    )

    if workspace and strategy is None:
        bound = _resolve_workspace_binding(workspace, state.get("workspace_bindings") or {}, profiles)
        if bound:
            return {"profile": bound, "reason": "workspace-binding"}

    candidates = [
        p for p in profiles
        if p["meta"].get("enabled_in_rotation", True)
        and not _is_in_cooldown(p["meta"])
        and p["name"] != exclude_profile
    ]
    if not candidates:
        candidates = [p for p in profiles if p["meta"].get("enabled_in_rotation", True) and not _is_in_cooldown(p["meta"])]
    if not candidates:
        candidates = [p for p in profiles if p["meta"].get("enabled_in_rotation", True)]
    if not candidates:
        raise RuntimeError("No eligible profiles available for routing.")

    if chosen_strategy == "round-robin":
        idx = int(state.get("round_robin_index", 0)) % len(candidates)
        picked = candidates[idx]
        update_state(lambda s: s.__setitem__("round_robin_index", (idx + 1) % len(candidates)))
        return {"profile": picked["name"], "reason": "round-robin"}

    if chosen_strategy == "earliest-reset":
        usable = [c for c in candidates if not is_profile_pool_exhausted(c, policy)]
        pool = usable or candidates
        picked = sorted(pool, key=_score_earliest_reset)[0]
        return {"profile": picked["name"], "reason": "earliest-reset"}

    picked = sorted(candidates, key=lambda c: _score_best_quota(c, policy), reverse=True)[0]
    return {"profile": picked["name"], "reason": "best-quota"}


def switch_profile(
    target_profile: Optional[str] = None,
    strategy: Optional[str] = None,
    target_app: str = "auto",
    workspace: Optional[str] = None,
    carry_last_convo: bool = False,
    source_profile: Optional[str] = None,
    close_source: Optional[bool] = None,
    fallback_strategy: Optional[str] = None,
) -> Dict[str, Any]:
    state = load_state()
    src = source_profile or state.get("last_active_profile")
    should_close = bool((state.get("routing_policy") or {}).get("close_source_on_switch", False)) if close_source is None else close_source

    if not target_profile:
        pick = pick_next_profile(
            strategy=strategy,
            workspace=workspace,
            exclude_profile=src,
            fallback_strategy=fallback_strategy,
        )
        dest = pick["profile"]
        reason = pick["reason"]
    else:
        dest = target_profile
        reason = "manual"

    carried = None
    handoff_note = None
    if carry_last_convo and src and src != dest:
        convos = list_conversations(src)
        if convos:
            latest = convos[0]
            carried = copy_conversation(src, latest["id"], dest, fork_new_id=False)
            handoff_note = build_handoff_note(src, dest, latest["id"])

    if should_close and src and src != dest:
        terminate_profile_processes(src)

    launch_res = launch_profile(dest, target=target_app, workspace=workspace)

    def _record(s: Dict[str, Any]) -> None:
        s["last_active_profile"] = dest
        hist = s.setdefault("switch_history", [])
        hist.insert(0, {
            "ts": utc_now_iso(),
            "from": src,
            "to": dest,
            "reason": reason,
            "target": launch_res["target"],
            "workspace": workspace,
            "carried_convo": carried["target_id"] if carried else None,
            "handoff_note": handoff_note,
        })
        s["switch_history"] = hist[:50]

    update_state(_record)
    return {
        "ok": True,
        "from": src,
        "to": dest,
        "reason": reason,
        "launch": launch_res,
        "carried_convo": carried,
        "handoff_note": handoff_note,
    }


def _connect_via_proxy(proxy_url: str, host: str, port: int, timeout: float) -> None:
    u = urllib.parse.urlparse(proxy_url.strip())
    scheme = (u.scheme or "").lower()
    px_host = u.hostname
    if not px_host:
        raise ValueError("Invalid proxy URL: missing host")
    if scheme.startswith("socks"):
        from .tunnels import _socks5_connect
        px_port = u.port or 1080
        sock = _socks5_connect(
            px_host,
            px_port,
            host,
            port,
            username=urllib.parse.unquote(u.username) if u.username else None,
            password=urllib.parse.unquote(u.password) if u.password else None,
            timeout=timeout,
        )
        sock.close()
        return

    px_port = u.port or (443 if scheme == "https" else 8080)
    with socket.create_connection((px_host, px_port), timeout=timeout) as sock:
        sock.settimeout(timeout)
        headers = [f"CONNECT {host}:{port} HTTP/1.1", f"Host: {host}:{port}"]
        if u.username is not None:
            cred = f"{urllib.parse.unquote(u.username)}:{urllib.parse.unquote(u.password or '')}".encode("utf-8")
            headers.append("Proxy-Authorization: Basic " + base64.b64encode(cred).decode("ascii"))
        req = "\r\n".join(headers) + "\r\n\r\n"
        sock.sendall(req.encode("latin-1"))
        buf = b""
        while b"\r\n\r\n" not in buf and len(buf) < 8192:
            chunk = sock.recv(1024)
            if not chunk:
                break
            buf += chunk
        status_line = buf.split(b"\r\n", 1)[0].decode("latin-1", errors="ignore")
        parts = status_line.split()
        if len(parts) < 2 or not parts[1].startswith("2"):
            raise ConnectionError(f"Proxy CONNECT failed: {status_line or 'empty response'}")


def check_network_preflight(proxy_url: Optional[str] = None, timeout: float = 4.0) -> Dict[str, Any]:
    """Test connectivity and latency to Google OAuth / AI endpoints (optionally via HTTP/SOCKS proxy)."""
    targets = [
        ("accounts.google.com", 443),
        ("oauth2.googleapis.com", 443),
        ("generativelanguage.googleapis.com", 443),
    ]
    endpoints = []
    reachable = True
    clean_proxy = proxy_url.strip() if proxy_url and proxy_url.strip() else None

    for host, port in targets:
        t0 = time.perf_counter()
        try:
            if clean_proxy:
                _connect_via_proxy(clean_proxy, host, port, timeout=timeout)
            else:
                with socket.create_connection((host, port), timeout=timeout):
                    pass
            ms = int((time.perf_counter() - t0) * 1000)
            endpoints.append({"host": host, "ok": True, "latency_ms": ms})
        except Exception as exc:
            reachable = False
            endpoints.append({"host": host, "ok": False, "error": str(exc)})

    public_ip = None
    country = None
    handlers = []
    if clean_proxy:
        handlers.append(urllib.request.ProxyHandler({"http": clean_proxy, "https": clean_proxy}))
    opener = urllib.request.build_opener(*handlers)
    try:
        req = urllib.request.Request("https://ipapi.co/json/", headers={"User-Agent": "AntigravityWing/0.2.1"})
        with opener.open(req, timeout=timeout) as resp:
            info = json.loads(resp.read().decode("utf-8"))
            public_ip = info.get("ip")
            country = info.get("country_name") or info.get("country")
    except Exception:
        try:
            req = urllib.request.Request("https://api.ipify.org?format=json", headers={"User-Agent": "AntigravityWing/0.2.1"})
            with opener.open(req, timeout=timeout) as resp:
                public_ip = json.loads(resp.read().decode("utf-8")).get("ip")
        except Exception:
            pass

    return {
        "reachable": reachable,
        "proxy_tested": clean_proxy,
        "endpoints": endpoints,
        "public_ip": public_ip,
        "country": country,
    }
