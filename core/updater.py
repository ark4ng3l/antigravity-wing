"""GitHub release/commit version checker and safe git update helper."""

from __future__ import annotations

import json
import os
import plistlib
import re
import subprocess
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .paths import discover_products, get_platform, get_real_home
from .state import load_state, update_state, utc_now_iso

ROOT_DIR = Path(__file__).resolve().parent.parent
CACHE_TTL_SECONDS = 900  # 15 minutes to respect unauthenticated GitHub API rate limits
_CLI_VER_CACHE: Dict[str, Any] = {"path": None, "version": None}
_LOCAL_VER_CACHE: Dict[str, Any] = {"ts": 0.0, "key": None, "val": None}


def get_wing_version() -> str:
    vf = ROOT_DIR / "VERSION"
    if vf.exists():
        return vf.read_text(encoding="utf-8").strip() or "0.2.1"
    return "0.2.1"


# Alias for backward compatibility
get_studio_version = get_wing_version


def _run_git(args: List[str], timeout: int = 8) -> Tuple[int, str]:
    flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
    try:
        proc = subprocess.run(
            ["git", *args],
            cwd=str(ROOT_DIR),
            capture_output=True,
            text=True,
            timeout=timeout,
            creationflags=flags,
        )
        out = (proc.stdout or proc.stderr or "").strip()
        return proc.returncode, out
    except Exception as exc:
        return 1, str(exc)


def _detect_git_info() -> Dict[str, Any]:
    if not (ROOT_DIR / ".git").exists():
        return {"is_git": False, "branch": None, "commit": None, "remote_repo": None, "dirty": False}

    rc_b, branch = _run_git(["rev-parse", "--abbrev-ref", "HEAD"])
    rc_c, commit = _run_git(["rev-parse", "--short", "HEAD"])
    rc_r, remote_url = _run_git(["remote", "get-url", "origin"])
    rc_s, status_out = _run_git(["status", "--porcelain"])

    repo_slug = None
    if rc_r == 0 and remote_url:
        m = re.search(r"github\.com[:/]([^/]+/[^/]+?)(?:\.git)?$", remote_url.strip())
        if m:
            repo_slug = m.group(1)

    return {
        "is_git": True,
        "branch": branch if rc_b == 0 else None,
        "commit": commit if rc_c == 0 else None,
        "remote_url": remote_url if rc_r == 0 else None,
        "remote_repo": repo_slug,
        "dirty": bool(status_out) if rc_s == 0 else False,
    }


def _parse_semver(ver: str) -> Tuple[int, ...]:
    clean = re.sub(r"^v", "", ver.strip(), flags=re.IGNORECASE)
    nums = [int(n) for n in re.findall(r"\d+", clean.split("-", 1)[0])[:4]]
    while len(nums) < 3:
        nums.append(0)
    return tuple(nums)


def is_newer_version(remote_tag: str, local_version: str) -> bool:
    if not remote_tag:
        return False
    return _parse_semver(remote_tag) > _parse_semver(local_version)


def get_local_versions(use_cache: bool = True) -> Dict[str, Any]:
    cache_key = (str(ROOT_DIR), str(get_real_home()), get_platform())
    if use_cache and _LOCAL_VER_CACHE["key"] == cache_key and (time.monotonic() - float(_LOCAL_VER_CACHE["ts"])) < 30.0:
        cached = _LOCAL_VER_CACHE["val"]
        if isinstance(cached, dict):
            return {**cached, "git": dict(cached.get("git") or {})}
    products = discover_products()
    agy_version = None
    ver_file = get_real_home() / ".gemini" / "bin" / "agy.version.json"
    if ver_file.exists():
        try:
            agy_version = json.loads(ver_file.read_text(encoding="utf-8")).get("version")
        except Exception:
            pass
    if not agy_version and products["cli"]["path"]:
        cli_p = products["cli"]["path"]
        if _CLI_VER_CACHE.get("path") == cli_p and _CLI_VER_CACHE.get("version"):
            agy_version = _CLI_VER_CACHE["version"]
        else:
            try:
                flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
                res = subprocess.run([cli_p, "--version"], capture_output=True, text=True, timeout=2.5, creationflags=flags)
                if res.returncode == 0 and (res.stdout or res.stderr):
                    m = re.search(r"(\d+\.\d+\.\d+(?:-[A-Za-z0-9.]+)?)", (res.stdout or "") + " " + (res.stderr or ""))
                    if m:
                        agy_version = m.group(1)
                        _CLI_VER_CACHE.update({"path": cli_p, "version": agy_version})
            except Exception:
                pass

    app_version = None
    plat = get_platform()
    app_path = products["app"]["path"] or products["ide"]["path"]
    if app_path:
        if plat == "windows" and os.name == "nt":
            try:
                p = app_path.replace("'", "''")
                res = subprocess.run(
                    ["powershell", "-NoProfile", "-Command", f"(Get-Item '{p}').VersionInfo.ProductVersion"],
                    capture_output=True,
                    text=True,
                    timeout=4,
                    creationflags=subprocess.CREATE_NO_WINDOW,
                )
                if res.returncode == 0 and res.stdout.strip():
                    app_version = res.stdout.strip()
            except Exception:
                pass
        elif plat == "darwin":
            plist_path = Path(app_path) / "Contents" / "Info.plist"
            if plist_path.exists():
                try:
                    with open(plist_path, "rb") as pf:
                        pl = plistlib.load(pf)
                    app_version = pl.get("CFBundleShortVersionString") or pl.get("CFBundleVersion")
                except Exception:
                    pass
        else:
            pkg_json = Path(app_path).resolve().parent / "resources" / "app" / "package.json"
            if pkg_json.exists():
                try:
                    app_version = json.loads(pkg_json.read_text(encoding="utf-8")).get("version")
                except Exception:
                    pass

    res = {
        "wing_version": get_wing_version(),
        "git": _detect_git_info(),
        "agy_cli_version": agy_version,
        "antigravity_app_version": app_version,
    }
    _LOCAL_VER_CACHE.update({"ts": time.monotonic(), "key": cache_key, "val": res})
    return {**res, "git": dict(res["git"])}


def _gh_get_json(url: str, timeout: int = 8) -> Tuple[int, Any]:
    headers = {
        "User-Agent": "AntigravityWing/0.2.1",
        "Accept": "application/vnd.github+json",
    }
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token.strip()}"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        return exc.code, {"message": exc.reason}


def check_github_repo(repo_slug: str, timeout: int = 8) -> Dict[str, Any]:
    """Query GitHub API for repo metadata, latest release tag, and latest commit."""
    slug = repo_slug.strip().strip("/")
    if not re.match(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$", slug):
        return {"repo": slug, "ok": False, "error": "Invalid GitHub repo format (expected owner/repo)"}

    try:
        st_repo, repo_data = _gh_get_json(f"https://api.github.com/repos/{slug}", timeout=timeout)
        if st_repo != 200:
            return {"repo": slug, "ok": False, "error": f"GitHub API HTTP {st_repo}: {repo_data.get('message', '')}"}

        default_branch = repo_data.get("default_branch", "main")
        stars = repo_data.get("stargazers_count", 0)
        html_url = repo_data.get("html_url", f"https://github.com/{slug}")

        latest_release = None
        release_url = None
        published_at = None
        st_rel, rel_data = _gh_get_json(f"https://api.github.com/repos/{slug}/releases/latest", timeout=timeout)
        if st_rel == 200 and isinstance(rel_data, dict):
            latest_release = rel_data.get("tag_name") or rel_data.get("name")
            release_url = rel_data.get("html_url")
            published_at = rel_data.get("published_at")

        latest_commit = None
        commit_date = None
        commit_msg = None
        st_com, com_data = _gh_get_json(
            f"https://api.github.com/repos/{slug}/commits?sha={default_branch}&per_page=1",
            timeout=timeout,
        )
        if st_com == 200 and isinstance(com_data, list) and com_data:
            top = com_data[0]
            latest_commit = (top.get("sha") or "")[:7]
            cinfo = top.get("commit") or {}
            commit_date = (cinfo.get("committer") or {}).get("date")
            commit_msg = (cinfo.get("message") or "").splitlines()[0][:90]

        return {
            "repo": slug,
            "ok": True,
            "html_url": html_url,
            "stars": stars,
            "default_branch": default_branch,
            "latest_release": latest_release,
            "release_url": release_url,
            "published_at": published_at,
            "latest_commit": latest_commit,
            "commit_date": commit_date,
            "commit_message": commit_msg,
            "checked_at": utc_now_iso(),
        }
    except Exception as exc:
        return {"repo": slug, "ok": False, "error": str(exc), "checked_at": utc_now_iso()}


def check_all_versions(force: bool = False, cache_only: bool = False) -> Dict[str, Any]:
    """Return local versions plus cached or freshly queried GitHub release/commit status."""
    st = load_state()
    updater_cfg = st.get("updater") or {}
    local = get_local_versions()

    wing_repo = (updater_cfg.get("wing_repo") or updater_cfg.get("studio_repo") or "").strip() or (local["git"].get("remote_repo") or "")
    tracked = list(updater_cfg.get("tracked_repos") or [])
    cache = dict(updater_cfg.get("cache") or {})

    now_dt = datetime.now(timezone.utc)
    repos_to_check = []
    if wing_repo:
        repos_to_check.append(wing_repo)
    for r in tracked:
        if r and r not in repos_to_check:
            repos_to_check.append(r)

    updated_any = False
    results: Dict[str, Dict[str, Any]] = {}
    to_fetch: List[str] = []

    for slug in repos_to_check:
        cached = cache.get(slug)
        use_cache = False
        if cache_only:
            results[slug] = cached if cached else {"repo": slug, "ok": True, "latest_release": None, "latest_commit": None, "checked_at": None}
            continue
        if not force and cached and cached.get("ok") and cached.get("checked_at"):
            try:
                cdt = datetime.fromisoformat(cached["checked_at"].replace("Z", "+00:00"))
                if (now_dt - cdt).total_seconds() < CACHE_TTL_SECONDS:
                    use_cache = True
            except Exception:
                pass
        if use_cache:
            results[slug] = cached
        else:
            to_fetch.append(slug)

    if to_fetch:
        with ThreadPoolExecutor(max_workers=min(6, len(to_fetch))) as pool:
            futs = {pool.submit(check_github_repo, slug, timeout=5): slug for slug in to_fetch}
            for fut, slug in futs.items():
                try:
                    fresh = fut.result()
                except Exception as exc:
                    fresh = {"repo": slug, "ok": False, "error": str(exc), "checked_at": utc_now_iso()}
                results[slug] = fresh
                cache[slug] = fresh
                updated_any = True

    if updated_any:
        update_state(lambda s: s.setdefault("updater", {}).__setitem__("cache", cache))

    wing_remote = results.get(wing_repo) if wing_repo else None
    update_available = False
    if wing_remote and wing_remote.get("ok"):
        if wing_remote.get("latest_release"):
            update_available = is_newer_version(wing_remote["latest_release"], local["wing_version"])
        elif local["git"].get("commit") and wing_remote.get("latest_commit"):
            update_available = local["git"]["commit"] != wing_remote["latest_commit"]

    return {
        "ok": True,
        "local": local,
        "wing_repo": wing_repo or None,
        "wing_remote": wing_remote,
        "update_available": update_available,
        "tracked": [results[r] for r in tracked if r in results],
    }


def apply_git_update() -> Dict[str, Any]:
    """Safely run `git pull --ff-only` when Antigravity Wing is linked to a clean git repository."""
    git_info = _detect_git_info()
    if not git_info["is_git"]:
        return {"ok": False, "error": "This folder is not a git repository. Configure a GitHub remote first."}
    if git_info["dirty"]:
        return {"ok": False, "error": "Local working tree has uncommitted changes; commit or stash before pulling."}
    rc, out = _run_git(["pull", "--ff-only"], timeout=30)
    if rc == 0:
        _LOCAL_VER_CACHE["ts"] = 0.0
    return {"ok": rc == 0, "output": out, "local_version": get_wing_version()}
