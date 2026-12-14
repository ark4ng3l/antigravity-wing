"""Pure-Python MCP stdio server exposing Antigravity Wing tools to Antigravity App, IDE, and agy CLI."""

from __future__ import annotations

import json
import sys
from typing import Any, Dict

from core.conversations import (
    check_orphaned_conversations,
    copy_conversation,
    get_conversation_preview,
    get_usage_analytics,
    search_conversations_globally,
)
from core.paths import discover_products
from core.profiles import (
    create_profile,
    list_profile_names,
    list_profiles_detailed,
    sync_settings_from_default,
)
from core.quota import refresh_all_quotas, refresh_due_quotas
from core.router import check_network_preflight, get_recommendations, switch_profile
from core.tunnels import add_tunnel, list_tunnels, start_tunnel, stop_tunnel, test_tunnel
from core.updater import check_all_versions, check_github_repo

TOOLS = [
    {
        "name": "list_profiles_and_quotas",
        "description": "List all Antigravity profiles, health, Google emails, installed surfaces (App/IDE/CLI), recommendations, and cached 5h/weekly quotas.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "refresh_profile_quotas",
        "description": "Refresh quota usage via official agy usage --json (set due_only=true to refresh only stale/reset accounts).",
        "inputSchema": {
            "type": "object",
            "properties": {"due_only": {"type": "boolean", "default": True}},
        },
    },
    {
        "name": "switch_account_profile",
        "description": "Switch to a target profile (or route via round-robin / best-quota / earliest-reset) on App, IDE, or CLI, optionally carrying the latest conversation.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "target_profile": {"type": "string"},
                "strategy": {"type": "string", "enum": ["round-robin", "best-quota", "earliest-reset"]},
                "target_app": {"type": "string", "enum": ["auto", "app", "ide", "cli"], "default": "auto"},
                "workspace": {"type": "string"},
                "carry_last_convo": {"type": "boolean", "default": False},
                "close_source": {"type": "boolean", "default": False},
            },
        },
    },
    {
        "name": "create_profile",
        "description": "Create a new isolated Antigravity profile (full or auth-only).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "auth_only": {"type": "boolean", "default": False},
            },
            "required": ["name"],
        },
    },
    {
        "name": "sync_settings",
        "description": "Sync settings.json, keybindings.json, snippets, and skills from Default into a target profile.",
        "inputSchema": {
            "type": "object",
            "properties": {"profile": {"type": "string"}, "include_skills": {"type": "boolean", "default": True}},
            "required": ["profile"],
        },
    },
    {
        "name": "copy_conversation",
        "description": "Copy or fork a conversation and its brain artifacts between profiles across App, IDE, and CLI surfaces.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "source_profile": {"type": "string"},
                "convo_id": {"type": "string"},
                "dest_profile": {"type": "string"},
                "fork": {"type": "boolean", "default": False},
            },
            "required": ["source_profile", "convo_id", "dest_profile"],
        },
    },
    {
        "name": "search_conversations",
        "description": "Search conversations across all Antigravity profiles and surfaces (App, IDE, CLI).",
        "inputSchema": {
            "type": "object",
            "properties": {"query": {"type": "string", "default": ""}},
        },
    },
    {
        "name": "get_conversation_preview",
        "description": "Inspect task.md, implementation_plan.md, walkthrough.md, and recent transcript turns of a conversation.",
        "inputSchema": {
            "type": "object",
            "properties": {"profile": {"type": "string"}, "convo_id": {"type": "string"}},
            "required": ["profile", "convo_id"],
        },
    },
    {
        "name": "check_orphaned_conversations",
        "description": "Run Conversation Guard to find conversations on disk missing from summary indexes.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "check_network_diagnostics",
        "description": "Check connectivity and latency to Google OAuth and Gemini endpoints, optionally through a standard HTTP proxy.",
        "inputSchema": {"type": "object", "properties": {"proxy_url": {"type": "string"}}},
    },
    {
        "name": "check_github_versions",
        "description": "Check local Antigravity Wing/agy versions and query GitHub latest releases and commits for Wing and tracked ecosystem repos.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "repo": {"type": "string", "description": "Optional specific owner/repo to check"},
                "force": {"type": "boolean", "default": False},
            },
        },
    },
    {
        "name": "list_tunnels_and_engines",
        "description": "List configured proxy/VPN tunnels (V2Ray/Xray, SOCKS5/HTTP, WireGuard, OpenVPN), default tunnel ID, and installed tunnel engines.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "add_and_test_tunnel",
        "description": "Import a tunnel URI/config (vless://, vmess://, trojan://, ss://, http://, socks5://, WireGuard .conf, OpenVPN .ovpn) and test connectivity.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "raw": {"type": "string", "description": "Share link, proxy URL, or raw config text"},
                "name": {"type": "string", "description": "Optional display name"},
                "test_after": {"type": "boolean", "default": True},
            },
            "required": ["raw"],
        },
    },
    {
        "name": "toggle_tunnel",
        "description": "Start, stop, or test a configured tunnel by its ID.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "tunnel_id": {"type": "string"},
                "action": {"type": "string", "enum": ["start", "stop", "test"], "default": "start"},
            },
            "required": ["tunnel_id"],
        },
    },
]


def _handle_tool(name: str, args: Dict[str, Any]) -> Any:
    if name == "list_profiles_and_quotas":
        profs = list_profiles_detailed()
        return {"products": discover_products(), "recommendations": get_recommendations(profiles=profs), "profiles": profs}
    if name == "refresh_profile_quotas":
        names = list_profile_names(include_default=True)
        return refresh_due_quotas(names) if args.get("due_only", True) else refresh_all_quotas(names)
    if name == "switch_account_profile":
        return switch_profile(
            target_profile=args.get("target_profile"),
            strategy=args.get("strategy"),
            target_app=args.get("target_app", "auto"),
            workspace=args.get("workspace"),
            carry_last_convo=bool(args.get("carry_last_convo", False)),
            close_source=args.get("close_source"),
        )
    if name == "create_profile":
        return create_profile(args["name"], auth_only=bool(args.get("auth_only", False)))
    if name == "sync_settings":
        return sync_settings_from_default(args["profile"], include_skills=bool(args.get("include_skills", True)))
    if name == "copy_conversation":
        return copy_conversation(
            src_profile=args["source_profile"],
            convo_id=args["convo_id"],
            dest_profile=args["dest_profile"],
            fork_new_id=bool(args.get("fork", False)),
        )
    if name == "search_conversations":
        return search_conversations_globally(list_profile_names(include_default=True), args.get("query", ""))
    if name == "get_conversation_preview":
        return get_conversation_preview(args["profile"], args["convo_id"])
    if name == "check_orphaned_conversations":
        return check_orphaned_conversations(list_profile_names(include_default=True))
    if name == "check_network_diagnostics":
        return check_network_preflight(proxy_url=args.get("proxy_url"))
    if name == "check_github_versions":
        return check_github_repo(args["repo"]) if args.get("repo") else check_all_versions(force=bool(args.get("force", False)))
    if name == "list_tunnels_and_engines":
        return list_tunnels()
    if name == "add_and_test_tunnel":
        added = add_tunnel(args["raw"], name=args.get("name"))
        if added.get("ok") and args.get("test_after", True):
            tid = (added.get("tunnel") or {}).get("id")
            if tid:
                added["test"] = test_tunnel(tid)
        return added
    if name == "toggle_tunnel":
        act = args.get("action", "start")
        tid = args["tunnel_id"]
        if act == "stop":
            return stop_tunnel(tid)
        if act == "test":
            return test_tunnel(tid)
        return start_tunnel(tid)
    raise ValueError(f"Unknown tool: {name}")


def _write_msg(msg: Dict[str, Any]) -> None:
    sys.stdout.write(json.dumps(msg, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def main() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        req = json.loads(line)
        rid = req.get("id")
        method = req.get("method")
        params = req.get("params") or {}

        if method == "initialize":
            _write_msg({
                "jsonrpc": "2.0",
                "id": rid,
                "result": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "antigravity-wing", "version": "0.2.1"},
                },
            })
        elif method == "notifications/initialized":
            continue
        elif method == "tools/list":
            _write_msg({"jsonrpc": "2.0", "id": rid, "result": {"tools": TOOLS}})
        elif method == "tools/call":
            try:
                res = _handle_tool(params.get("name", ""), params.get("arguments") or {})
                _write_msg({
                    "jsonrpc": "2.0",
                    "id": rid,
                    "result": {"content": [{"type": "text", "text": json.dumps(res, indent=2, ensure_ascii=False)}]},
                })
            except Exception as exc:
                _write_msg({
                    "jsonrpc": "2.0",
                    "id": rid,
                    "result": {"isError": True, "content": [{"type": "text", "text": str(exc)}]},
                })
        elif rid is not None:
            _write_msg({"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": f"Method not found: {method}"}})


if __name__ == "__main__":
    main()
