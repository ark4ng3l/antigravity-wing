"""Unified CLI entrypoint for Antigravity Wing."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from core.auth import check_cli_auth_status, start_cli_login
from core.conversations import (
    check_orphaned_conversations,
    copy_conversation,
    export_conversation_zip,
    import_conversation_zip,
    list_conversations,
)
from core.paths import discover_products
from core.profiles import (
    clone_profile,
    create_profile,
    delete_profile,
    export_profile_zip,
    get_completion_script,
    get_storage_stats,
    import_profile_zip,
    install_extension_and_mcp,
    launch_profile,
    list_profile_names,
    list_profiles_detailed,
    rename_profile,
    restore_recovery_profile,
    run_doctor,
)
from core.quota import fetch_profile_quota, refresh_all_quotas, refresh_due_quotas
from core.router import check_network_preflight, switch_profile
from core.state import update_state
from core.tunnels import (
    add_tunnel,
    delete_tunnel,
    list_tunnels,
    set_default_tunnel,
    start_tunnel,
    stop_tunnel,
    test_tunnel,
)
from core.updater import apply_git_update, check_all_versions, check_github_repo, get_local_versions
from server import run_server
from tray import launch_tray


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="wing", description="Antigravity Wing CLI")
    parser.add_argument("--debug", action="store_true", help="Show full Python traceback on errors")
    sub = parser.add_subparsers(dest="cmd")

    srv = sub.add_parser("server", help="Start Antigravity Wing Web UI & Local API server")
    srv.add_argument("--port", type=int, default=20129)
    srv.add_argument("--no-browser", action="store_true")

    sub.add_parser("tray", help="Launch Windows System Tray icon + background server")
    sub.add_parser("products", help="Detect installed Antigravity App, IDE, and CLI")

    net = sub.add_parser("network", help="Run network pre-flight check")
    net.add_argument("--proxy", help="Optional standard HTTP proxy URL")

    sub.add_parser("doctor", help="Check system health")
    sub.add_parser("stats", help="Show disk usage across profiles and templates")

    st = sub.add_parser("status", help="Show all profiles, emails, health, running state, and cached quota")
    st.add_argument("--json", action="store_true")

    q = sub.add_parser("quota", help="Fetch live quota for one or all profiles")
    q.add_argument("profile", nargs="?", help="Profile name (omit for all)")

    sub.add_parser("refresh-due", help="Refresh only stale/due profile quotas")

    sw = sub.add_parser("switch", help="Smart switch profile (round-robin, best-quota, earliest-reset, or explicit)")
    sw.add_argument("--profile", "-p", help="Explicit target profile")
    sw.add_argument("--strategy", "-s", choices=["round-robin", "best-quota", "earliest-reset"])
    sw.add_argument("--target", "-t", default="auto", choices=["auto", "app", "ide", "cli"])
    sw.add_argument("--workspace", "-w", help="Workspace folder to open")
    sw.add_argument("--carry-convo", action="store_true", help="Copy latest conversation to destination profile")
    sw.add_argument("--close-source", action="store_true", help="Close previous profile processes on switch")

    ln = sub.add_parser("launch", help="Launch a profile on App, IDE, or CLI")
    ln.add_argument("profile")
    ln.add_argument("--target", "-t", default="auto", choices=["auto", "app", "ide", "cli"])
    ln.add_argument("--workspace", "-w")

    nw = sub.add_parser("new", help="Create a new profile")
    nw.add_argument("name")
    nw.add_argument("--auth-only", action="store_true")
    nw.add_argument("--from-template")
    nw.add_argument("--shortcut", action="store_true")

    rn = sub.add_parser("rename", help="Rename a profile")
    rn.add_argument("old_name")
    rn.add_argument("new_name")

    cl = sub.add_parser("clone", help="Clone a profile")
    cl.add_argument("src")
    cl.add_argument("dest")

    dl = sub.add_parser("delete", help="Delete a profile (moves to recovery bin by default)")
    dl.add_argument("name")
    dl.add_argument("--hard", action="store_true", help="Permanently delete instead of soft-delete")

    rs = sub.add_parser("restore", help="Restore a deleted profile from recovery bin")
    rs.add_argument("folder")
    rs.add_argument("--as-name")

    ex = sub.add_parser("export", help="Export a profile to .zip")
    ex.add_argument("name")
    ex.add_argument("zip_path")

    im = sub.add_parser("import", help="Import a profile from .zip")
    im.add_argument("zip_path")
    im.add_argument("--as-name")

    lg = sub.add_parser("login", help="Start isolated agy login for a profile")
    lg.add_argument("profile")
    lg.add_argument("--status", action="store_true")

    cv = sub.add_parser("convo", help="List, copy, export, import, or check orphaned conversations")
    cv.add_argument("action", choices=["list", "copy", "export", "import", "orphans"])
    cv.add_argument("args", nargs="*")

    sub.add_parser("install-integrations", help="Install IDE Extension and register MCP Server across profiles")

    cp = sub.add_parser("completion", help="Print shell completion script")
    cp.add_argument("shell", nargs="?", default=None, choices=["powershell", "bash", "zsh"])

    vr = sub.add_parser("version", help="Check local & GitHub versions/releases")
    vr.add_argument("--check", action="store_true", help="Query GitHub API for latest releases and commits")
    vr.add_argument("--force", action="store_true", help="Bypass 15-minute GitHub cache")
    vr.add_argument("--repo", help="Check a specific owner/repo on GitHub")
    vr.add_argument("--set-wing-repo", "--set-studio-repo", dest="set_wing_repo", help="Save your Antigravity Wing GitHub repo slug (owner/repo)")
    vr.add_argument("--pull", action="store_true", help="Run git pull --ff-only if configured")

    tn = sub.add_parser("tunnels", help="Manage V2Ray/Xray, SOCKS5/HTTP, WireGuard, and OpenVPN tunnels")
    tn.add_argument("action", choices=["list", "add", "start", "stop", "test", "delete", "default"])
    tn.add_argument("target", nargs="?", help="Tunnel URI/config path (for add), 'none' (for default), or tunnel ID")
    tn.add_argument("--name", help="Optional display name when adding a tunnel")
    return parser


def _dispatch(args: argparse.Namespace) -> None:
    if not args.cmd or args.cmd == "server":
        run_server(port=getattr(args, "port", 20129), open_browser=not getattr(args, "no_browser", False))
    elif args.cmd == "tray":
        launch_tray()
    elif args.cmd == "products":
        print(json.dumps(discover_products(), indent=2))
    elif args.cmd == "network":
        print(json.dumps(check_network_preflight(proxy_url=args.proxy), indent=2))
    elif args.cmd == "doctor":
        print(json.dumps(run_doctor(), indent=2))
    elif args.cmd == "stats":
        print(json.dumps(get_storage_stats(), indent=2))
    elif args.cmd == "status":
        data = list_profiles_detailed()
        if args.json:
            print(json.dumps(data, indent=2))
        else:
            for p in data:
                sm = (p.get("quota") or {}).get("summary") or {}
                h5 = f"{sm['five_hour_percent']}%" if sm.get("five_hour_percent") is not None else "-"
                wk = f"{sm['weekly_percent']}%" if sm.get("weekly_percent") is not None else "-"
                run = ",".join(p["running_surfaces"]) or "stopped"
                print(f"{p['name']:<16} {p['mode']:<10} {p['health']:<15} {run:<10} {p['email'] or '(no email)':<28} 5h:{h5:<6} W:{wk}")
    elif args.cmd == "quota":
        if args.profile:
            print(json.dumps(fetch_profile_quota(args.profile), indent=2))
        else:
            print(json.dumps(refresh_all_quotas(list_profile_names(include_default=True)), indent=2))
    elif args.cmd == "refresh-due":
        print(json.dumps(refresh_due_quotas(list_profile_names(include_default=True)), indent=2))
    elif args.cmd == "switch":
        print(json.dumps(switch_profile(
            target_profile=args.profile,
            strategy=args.strategy,
            target_app=args.target,
            workspace=args.workspace,
            carry_last_convo=args.carry_convo,
            close_source=True if args.close_source else None,
        ), indent=2))
    elif args.cmd == "launch":
        print(json.dumps(launch_profile(args.profile, target=args.target, workspace=args.workspace), indent=2))
    elif args.cmd == "new":
        print(json.dumps(create_profile(args.name, auth_only=args.auth_only, from_template=args.from_template, make_shortcut=args.shortcut), indent=2))
    elif args.cmd == "rename":
        print(json.dumps(rename_profile(args.old_name, args.new_name), indent=2))
    elif args.cmd == "clone":
        print(json.dumps(clone_profile(args.src, args.dest), indent=2))
    elif args.cmd == "delete":
        print(json.dumps(delete_profile(args.name, soft_delete=not args.hard), indent=2))
    elif args.cmd == "restore":
        print(json.dumps(restore_recovery_profile(args.folder, new_name=args.as_name), indent=2))
    elif args.cmd == "export":
        print(str(export_profile_zip(args.name, Path(args.zip_path))))
    elif args.cmd == "import":
        print(json.dumps(import_profile_zip(Path(args.zip_path), custom_name=args.as_name), indent=2))
    elif args.cmd == "login":
        print(json.dumps(check_cli_auth_status(args.profile) if args.status else start_cli_login(args.profile, no_browser=False), indent=2))
    elif args.cmd == "convo":
        if args.action == "list":
            prof = args.args[0] if args.args else "Default"
            for c in list_conversations(prof):
                print(f"{c['id'][:12]}  {c['surface']:<16}  {c['mtime']}  {c['title']}")
        elif args.action == "copy":
            if len(args.args) < 3:
                sys.exit("Usage: wing convo copy <src> <convo_id> <dest>")
            print(json.dumps(copy_conversation(args.args[0], args.args[1], args.args[2]), indent=2))
        elif args.action == "export":
            if len(args.args) < 3:
                sys.exit("Usage: wing convo export <profile> <convo_id> <zip_path>")
            print(str(export_conversation_zip(args.args[0], args.args[1], Path(args.args[2]))))
        elif args.action == "import":
            if len(args.args) < 2:
                sys.exit("Usage: wing convo import <zip_path> <dest_profile>")
            print(json.dumps(import_conversation_zip(Path(args.args[0]), args.args[1], fork_new_id=True), indent=2))
        elif args.action == "orphans":
            print(json.dumps(check_orphaned_conversations(list_profile_names(include_default=True)), indent=2))
    elif args.cmd == "install-integrations":
        print(json.dumps(install_extension_and_mcp(), indent=2))
    elif args.cmd == "completion":
        print(get_completion_script(args.shell))
    elif args.cmd == "version":
        if args.set_wing_repo is not None:
            update_state(lambda s: s.setdefault("updater", {}).__setitem__("wing_repo", args.set_wing_repo.strip()))
        if args.pull:
            print(json.dumps(apply_git_update(), indent=2))
        elif args.repo:
            print(json.dumps(check_github_repo(args.repo), indent=2))
        elif args.check or args.force:
            print(json.dumps(check_all_versions(force=args.force), indent=2))
        else:
            print(json.dumps(get_local_versions(), indent=2))
    elif args.cmd == "tunnels":
        act = args.action
        if act == "list":
            print(json.dumps(list_tunnels(), indent=2))
        elif act == "add":
            if not args.target:
                sys.exit("Usage: wing tunnels add <uri-or-config-or-file> [--name NAME]")
            raw = args.target
            p = Path(raw)
            if p.exists() and p.is_file():
                raw = p.read_text(encoding="utf-8", errors="ignore")
            print(json.dumps(add_tunnel(raw, name=args.name), indent=2))
        elif act == "default":
            tid = None if not args.target or args.target.lower() == "none" else args.target
            print(json.dumps(set_default_tunnel(tid), indent=2))
        else:
            if not args.target:
                sys.exit(f"Usage: wing tunnels {act} <tunnel_id>")
            fn = {"start": start_tunnel, "stop": stop_tunnel, "test": test_tunnel, "delete": delete_tunnel}[act]
            print(json.dumps(fn(args.target), indent=2))


def main() -> None:
    parser = _build_parser()
    args = parser.parse_args()
    try:
        _dispatch(args)
    except KeyboardInterrupt:
        sys.exit(130)
    except Exception as exc:
        if getattr(args, "debug", False):
            raise
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
