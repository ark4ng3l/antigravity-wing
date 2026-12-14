"""Multi-protocol Tunnel & Proxy Manager for Antigravity Wing.

Supports:
- Direct HTTP/HTTPS proxies
- SOCKS5/SOCKS5h proxies via a pure-Python local HTTP-to-SOCKS5 CONNECT bridge
- V2Ray / Xray / Sing-Box links (vless://, vmess://, trojan://, ss://) and JSON configs
- WireGuard (.conf) via user-space sing-box outbound or system WireGuard CLI
- OpenVPN (.ovpn) via system OpenVPN CLI
"""

from __future__ import annotations

import atexit
import base64
from collections import deque
import json
import os
import re
import select
import shutil
import socket
import struct
import subprocess
import threading
import time
import urllib.parse
import urllib.request
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .paths import get_platform, get_real_home, get_wing_data_dir
from .state import load_state, update_state

_ACTIVE_BRIDGES: Dict[str, Dict[str, Any]] = {}
_ACTIVE_PROCS: Dict[str, Dict[str, Any]] = {}
_RUNTIME_LOCK = threading.RLock()
_ENGINES_CACHE: Dict[str, Any] = {"ts": 0.0, "key": None, "val": None}


def _tunnels_dir() -> Path:
    d = get_wing_data_dir() / "tunnels"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _hidden_flags() -> int:
    return subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def detect_tunnel_engines(use_cache: bool = True) -> Dict[str, Dict[str, Any]]:
    """Detect user-installed tunnel binaries across Windows, macOS, and Linux."""
    real_home = get_real_home()
    wing_bin = get_wing_data_dir() / "bin"
    plat = get_platform()
    cache_key = (plat, str(real_home), str(wing_bin), os.environ.get("PATH", ""))
    if use_cache and _ENGINES_CACHE["key"] == cache_key and (time.monotonic() - float(_ENGINES_CACHE["ts"])) < 15.0:
        cached = _ENGINES_CACHE["val"]
        if isinstance(cached, dict):
            return {k: dict(v) for k, v in cached.items()}
    ext = ".exe" if plat == "windows" else ""

    def _find(names: List[str], extra_paths: List[Path]) -> Optional[str]:
        for nm in names:
            w = shutil.which(nm)
            if w:
                return w
        for p in extra_paths:
            if p.exists():
                return str(p)
        return None

    sing_box = _find(
        [f"sing-box{ext}", "sing-box"],
        [wing_bin / f"sing-box{ext}", real_home / ".local" / "bin" / f"sing-box{ext}"],
    )
    xray = _find(
        [f"xray{ext}", "xray", f"v2ray{ext}", "v2ray"],
        [wing_bin / f"xray{ext}", real_home / ".local" / "bin" / f"xray{ext}"],
    )
    wg = _find(
        ["wireguard.exe", "wg-quick", "wg"] if plat == "windows" else ["wg-quick", "wg"],
        [Path(r"C:\Program Files\WireGuard\wireguard.exe")] if plat == "windows" else [],
    )
    ovpn = _find(
        ["openvpn.exe", "openvpn"] if plat == "windows" else ["openvpn"],
        [Path(r"C:\Program Files\OpenVPN\bin\openvpn.exe")] if plat == "windows" else [],
    )

    res = {
        "python_bridge": {"installed": True, "path": "built-in (HTTP / SOCKS5->HTTP)"},
        "sing_box": {"installed": bool(sing_box), "path": sing_box},
        "xray": {"installed": bool(xray), "path": xray},
        "wireguard": {"installed": bool(wg), "path": wg},
        "openvpn": {"installed": bool(ovpn), "path": ovpn},
    }
    _ENGINES_CACHE.update({"ts": time.monotonic(), "key": cache_key, "val": res})
    return {k: dict(v) for k, v in res.items()}


# ---------------------------------------------------------------------------
# Pure-Python Local HTTP -> SOCKS5 Bridge (with remote DNS resolution)
# ---------------------------------------------------------------------------

def _recv_exact(sock: socket.socket, n: int) -> bytes:
    buf = bytearray()
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            raise ConnectionError("Unexpected EOF from SOCKS5 peer")
        buf.extend(chunk)
    return bytes(buf)


def _socks5_connect(
    socks_host: str,
    socks_port: int,
    target_host: str,
    target_port: int,
    username: Optional[str] = None,
    password: Optional[str] = None,
    timeout: float = 10.0,
) -> socket.socket:
    sock = socket.create_connection((socks_host, socks_port), timeout=timeout)
    methods = [0x00, 0x02] if (username is not None) else [0x00]
    sock.sendall(bytes([0x05, len(methods), *methods]))
    resp = _recv_exact(sock, 2)
    if resp[0] != 0x05:
        sock.close()
        raise ConnectionError("Invalid SOCKS5 greeting response")

    chosen = resp[1]
    if chosen == 0x02:
        u_b = (username or "").encode("utf-8")
        p_b = (password or "").encode("utf-8")
        sock.sendall(bytes([0x01, len(u_b)]) + u_b + bytes([len(p_b)]) + p_b)
        auth_resp = _recv_exact(sock, 2)
        if auth_resp[1] != 0x00:
            sock.close()
            raise PermissionError("SOCKS5 authentication failed")
    elif chosen == 0xFF:
        sock.close()
        raise PermissionError("SOCKS5 proxy rejected authentication methods")

    host_b = target_host.encode("utf-8")
    req = bytes([0x05, 0x01, 0x00, 0x03, len(host_b)]) + host_b + struct.pack("!H", target_port)
    sock.sendall(req)

    head = _recv_exact(sock, 4)
    if head[1] != 0x00:
        sock.close()
        raise ConnectionError(f"SOCKS5 CONNECT failed with status {head[1]}")

    atyp = head[3]
    if atyp == 0x01:
        _recv_exact(sock, 6)
    elif atyp == 0x03:
        ln = _recv_exact(sock, 1)[0]
        _recv_exact(sock, ln + 2)
    elif atyp == 0x04:
        _recv_exact(sock, 18)
    return sock


def _pipe_sockets(a: socket.socket, b: socket.socket) -> None:
    readable = [a, b]
    try:
        while readable:
            r, _, _ = select.select(readable, [], [], 30.0)
            if not r:
                continue
            for s in r:
                data = s.recv(65536)
                dst = b if s is a else a
                if not data:
                    readable.remove(s)
                    try:
                        dst.shutdown(socket.SHUT_WR)
                    except OSError:
                        pass
                else:
                    dst.sendall(data)
    except OSError:
        pass
    finally:
        for s in (a, b):
            try:
                s.close()
            except OSError:
                pass


def _handle_bridge_client(client: socket.socket, socks_cfg: Dict[str, Any]) -> None:
    try:
        buf = b""
        while b"\r\n\r\n" not in buf and len(buf) < 16384:
            chunk = client.recv(4096)
            if not chunk:
                client.close()
                return
            buf += chunk

        head_bytes, rest = buf.split(b"\r\n\r\n", 1)
        lines = head_bytes.decode("latin-1", errors="ignore").split("\r\n")
        if not lines:
            client.close()
            return

        parts = lines[0].split()
        if len(parts) < 3:
            client.close()
            return
        method, target, version = parts[0].upper(), parts[1], parts[2]

        if method == "CONNECT":
            if ":" in target:
                thost, tport_s = target.rsplit(":", 1)
                tport = int(tport_s)
            else:
                thost, tport = target, 443
            remote = _socks5_connect(
                socks_cfg["host"],
                int(socks_cfg["port"]),
                thost.strip("[]"),
                tport,
                socks_cfg.get("username"),
                socks_cfg.get("password"),
            )
            client.sendall(f"{version} 200 Connection Established\r\n\r\n".encode("ascii"))
            if rest:
                remote.sendall(rest)
            _pipe_sockets(client, remote)
        else:
            parsed = urllib.parse.urlparse(target)
            thost = parsed.hostname or ""
            tport = parsed.port or (443 if parsed.scheme == "https" else 80)
            remote = _socks5_connect(
                socks_cfg["host"],
                int(socks_cfg["port"]),
                thost,
                tport,
                socks_cfg.get("username"),
                socks_cfg.get("password"),
            )
            path_q = parsed.path or "/"
            if parsed.query:
                path_q += "?" + parsed.query
            fwd_headers = [h for h in lines[1:] if not h.lower().startswith("proxy-connection:")]
            rebuilt = f"{method} {path_q} {version}\r\n" + "\r\n".join(fwd_headers) + "\r\n\r\n"
            remote.sendall(rebuilt.encode("latin-1") + rest)
            _pipe_sockets(client, remote)
    except Exception:
        try:
            client.sendall(b"HTTP/1.1 502 Bad Gateway\r\n\r\n")
        except OSError:
            pass
        try:
            client.close()
        except OSError:
            pass


def start_socks_bridge(tunnel_id: str, socks_cfg: Dict[str, Any]) -> int:
    with _RUNTIME_LOCK:
        existing = _ACTIVE_BRIDGES.get(tunnel_id)
        if existing and existing.get("running"):
            return int(existing["port"])

        srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind(("127.0.0.1", 0))
        srv.listen(64)
        port = int(srv.getsockname()[1])
        info = {"running": True, "port": port, "socket": srv}
        _ACTIVE_BRIDGES[tunnel_id] = info

        def _accept_loop():
            while info["running"]:
                try:
                    srv.settimeout(1.0)
                    try:
                        cli, _ = srv.accept()
                    except socket.timeout:
                        continue
                    threading.Thread(
                        target=_handle_bridge_client, args=(cli, socks_cfg), daemon=True
                    ).start()
                except OSError:
                    break

        threading.Thread(target=_accept_loop, daemon=True).start()
        return port


def stop_socks_bridge(tunnel_id: str) -> None:
    with _RUNTIME_LOCK:
        info = _ACTIVE_BRIDGES.pop(tunnel_id, None)
        if info:
            info["running"] = False
            try:
                info["socket"].close()
            except OSError:
                pass


# ---------------------------------------------------------------------------
# Multi-Format Config Parsers (Proxy, VLESS, VMess, Trojan, SS, WireGuard, OVPN)
# ---------------------------------------------------------------------------

def _b64_decode_padded(s: str) -> str:
    s = s.strip().replace("-", "+").replace("_", "/")
    pad = (-len(s)) % 4
    return base64.b64decode(s + ("=" * pad)).decode("utf-8", errors="ignore")


def parse_wireguard_conf(raw: str) -> Dict[str, Any]:
    iface: Dict[str, str] = {}
    peer: Dict[str, str] = {}
    section = ""
    for line in raw.splitlines():
        clean = line.strip()
        if not clean or clean.startswith("#") or clean.startswith(";"):
            continue
        if clean.startswith("[") and clean.endswith("]"):
            section = clean[1:-1].strip().lower()
            continue
        if "=" in clean:
            k, v = [p.strip() for p in clean.split("=", 1)]
            if section == "interface":
                iface[k.lower()] = v
            elif section == "peer":
                peer[k.lower()] = v

    if not iface.get("privatekey") or not peer.get("publickey") or not peer.get("endpoint"):
        raise ValueError("Invalid WireGuard .conf: missing PrivateKey, PublicKey, or Endpoint")

    ep_host, ep_port_s = peer["endpoint"].rsplit(":", 1)
    addrs = [a.strip() for a in (iface.get("address") or "10.0.0.2/32").split(",") if a.strip()]
    mtu = int(iface.get("mtu") or 1420)
    reserved_raw = peer.get("reserved")
    reserved = None
    if reserved_raw:
        try:
            reserved = [int(x.strip()) for x in reserved_raw.split(",") if x.strip()]
        except ValueError:
            reserved = None

    return {
        "protocol": "wireguard",
        "server": ep_host.strip("[]"),
        "port": int(ep_port_s),
        "local_address": addrs,
        "private_key": iface["privatekey"],
        "peer_public_key": peer["publickey"],
        "preshared_key": peer.get("presharedkey"),
        "mtu": mtu,
        "reserved": reserved,
        "raw_conf": raw,
    }


def parse_tunnel_input(raw_input: str, name: Optional[str] = None) -> Dict[str, Any]:
    """Parse HTTP/SOCKS5, vless://, vmess://, trojan://, ss://, JSON, WireGuard .conf, or OpenVPN .ovpn."""
    raw = raw_input.strip()
    if not raw:
        raise ValueError("Empty tunnel config or URL.")

    tid = str(uuid.uuid4())[:8]

    # 1. Standard proxy URL
    if re.match(r"^(https?|socks5h?|socks4a?)://", raw, re.IGNORECASE):
        u = urllib.parse.urlparse(raw)
        scheme = u.scheme.lower()
        if not u.hostname:
            raise ValueError("Invalid proxy URL: missing host.")
        port = u.port or (1080 if scheme.startswith("socks") else 8080)
        if not (1 <= int(port) <= 65535):
            raise ValueError("Invalid proxy port.")
        return {
            "id": tid,
            "name": name or f"{scheme.upper()} {u.hostname}:{port}",
            "kind": "socks5" if scheme.startswith("socks") else "http",
            "scheme": scheme,
            "url": raw,
            "host": u.hostname,
            "port": port,
            "username": urllib.parse.unquote(u.username) if u.username else None,
            "password": urllib.parse.unquote(u.password) if u.password else None,
        }

    # 2. vless://
    if raw.lower().startswith("vless://"):
        u = urllib.parse.urlparse(raw)
        qs = urllib.parse.parse_qs(u.query)
        uid = (u.username or "").strip()
        host = (u.hostname or "").strip()
        port = u.port or 443
        if not uid or not host or not (1 <= int(port) <= 65535):
            raise ValueError("Invalid VLESS URI: expected vless://<uuid>@<host>:<port>.")
        label = urllib.parse.unquote(u.fragment) if u.fragment else f"VLESS {host}:{port}"
        return {
            "id": tid,
            "name": name or label,
            "kind": "vless",
            "raw_uri": raw,
            "uuid": uid,
            "server": host,
            "port": port,
            "params": {k: v[0] for k, v in qs.items()},
        }

    # 3. vmess://
    if raw.lower().startswith("vmess://"):
        try:
            payload = json.loads(_b64_decode_padded(raw[8:]))
        except Exception as exc:
            raise ValueError(f"Invalid VMess URI payload: {exc}") from exc
        if not isinstance(payload, dict) or not payload.get("add") or not payload.get("id"):
            raise ValueError("Invalid VMess URI: missing server ('add') or 'id'.")
        port = int(payload.get("port") or 443)
        label = payload.get("ps") or f"VMess {payload.get('add')}:{port}"
        return {
            "id": tid,
            "name": name or label,
            "kind": "vmess",
            "raw_uri": raw,
            "server": str(payload["add"]).strip(),
            "port": port,
            "vmess": payload,
        }

    # 4. trojan://
    if raw.lower().startswith("trojan://"):
        u = urllib.parse.urlparse(raw)
        qs = urllib.parse.parse_qs(u.query)
        pwd = urllib.parse.unquote(u.username or "").strip()
        host = (u.hostname or "").strip()
        port = u.port or 443
        if not pwd or not host or not (1 <= int(port) <= 65535):
            raise ValueError("Invalid Trojan URI: expected trojan://<password>@<host>:<port>.")
        label = urllib.parse.unquote(u.fragment) if u.fragment else f"Trojan {host}:{port}"
        return {
            "id": tid,
            "name": name or label,
            "kind": "trojan",
            "raw_uri": raw,
            "password": pwd,
            "server": host,
            "port": port,
            "params": {k: v[0] for k, v in qs.items()},
        }

    # 5. ss:// (Shadowsocks SIP002 or Legacy Base64)
    if raw.lower().startswith("ss://"):
        body_part = raw[5:]
        frag = ""
        if "#" in body_part:
            body_part, frag = body_part.split("#", 1)
        body_part = body_part.split("?", 1)[0].strip()
        label = urllib.parse.unquote(frag) if frag else "Shadowsocks"

        if "@" in body_part:
            cred_part, addr_part = body_part.rsplit("@", 1)
            userinfo = urllib.parse.unquote(cred_part)
            if ":" not in userinfo:
                userinfo = _b64_decode_padded(userinfo)
        else:
            decoded = _b64_decode_padded(body_part)
            if "@" not in decoded:
                raise ValueError("Invalid Shadowsocks URI: missing '@host:port'.")
            userinfo, addr_part = decoded.rsplit("@", 1)

        if ":" not in userinfo or ":" not in addr_part:
            raise ValueError("Invalid Shadowsocks URI: expected method:password@host:port.")
        method, pwd = userinfo.split(":", 1)
        host, port_s = addr_part.rsplit(":", 1)
        host = host.strip("[]")
        port = int(port_s)
        if not method or not pwd or not host or not (1 <= port <= 65535):
            raise ValueError("Invalid Shadowsocks URI fields.")
        return {
            "id": tid,
            "name": name or f"{label} ({host}:{port})",
            "kind": "shadowsocks",
            "raw_uri": raw,
            "server": host,
            "port": port,
            "method": method,
            "password": pwd,
        }

    # 6. WireGuard .conf
    if "[interface]" in raw.lower() and "[peer]" in raw.lower():
        wg = parse_wireguard_conf(raw)
        return {
            "id": tid,
            "name": name or f"WireGuard {wg['server']}:{wg['port']}",
            "kind": "wireguard",
            "wireguard": wg,
        }

    # 7. OpenVPN .ovpn
    if re.search(r"^(client|remote\s+|dev\s+tun|proto\s+)", raw, re.MULTILINE | re.IGNORECASE):
        m = re.search(r"^remote\s+(\S+)", raw, re.MULTILINE | re.IGNORECASE)
        host = m.group(1) if m else "openvpn"
        return {
            "id": tid,
            "name": name or f"OpenVPN {host}",
            "kind": "openvpn",
            "raw_ovpn": raw,
        }

    # 8. Raw JSON (sing-box or xray)
    if raw.startswith("{"):
        obj = json.loads(raw)
        return {
            "id": tid,
            "name": name or "Custom JSON Config",
            "kind": "json",
            "json_config": obj,
        }

    raise ValueError("Unsupported config format. Supported: http/socks5 URL, vless://, vmess://, trojan://, ss://, WireGuard .conf, OpenVPN .ovpn, or JSON.")


def _vmess_tls_enabled(vm: Dict[str, Any]) -> bool:
    return str(vm.get("tls") or "").strip().lower() in ("tls", "1", "true", "yes")


def _build_sing_box_transport(net: str, params: Dict[str, Any], fallback_host: str) -> Optional[Dict[str, Any]]:
    kind = (net or "tcp").strip().lower()
    if kind == "ws":
        return {
            "type": "ws",
            "path": params.get("path") or "/",
            "headers": {"Host": params.get("host") or fallback_host},
        }
    if kind == "grpc":
        return {"type": "grpc", "service_name": params.get("serviceName") or ""}
    return None


def _build_sing_box_config(tunnel: Dict[str, Any], local_port: int) -> Dict[str, Any]:
    kind = tunnel["kind"]
    outbound: Dict[str, Any]

    if kind == "wireguard":
        wg = tunnel["wireguard"]
        outbound = {
            "type": "wireguard",
            "tag": "proxy",
            "server": wg["server"],
            "server_port": wg["port"],
            "local_address": wg["local_address"],
            "private_key": wg["private_key"],
            "peer_public_key": wg["peer_public_key"],
            "mtu": wg["mtu"],
        }
        if wg.get("preshared_key"):
            outbound["pre_shared_key"] = wg["preshared_key"]
        if wg.get("reserved"):
            outbound["reserved"] = wg["reserved"]
    elif kind == "vless":
        p = tunnel.get("params") or {}
        outbound = {
            "type": "vless",
            "tag": "proxy",
            "server": tunnel["server"],
            "server_port": int(tunnel["port"]),
            "uuid": tunnel["uuid"],
        }
        if p.get("flow"):
            outbound["flow"] = p["flow"]
        sec = (p.get("security") or "").lower()
        if sec in ("tls", "reality"):
            tls_obj: Dict[str, Any] = {"enabled": True, "server_name": p.get("sni") or tunnel["server"]}
            if p.get("fp"):
                tls_obj["utls"] = {"enabled": True, "fingerprint": p["fp"]}
            if sec == "reality":
                tls_obj["reality"] = {"enabled": True, "public_key": p.get("pbk", ""), "short_id": p.get("sid", "")}
            outbound["tls"] = tls_obj
        tr = _build_sing_box_transport(p.get("type") or "tcp", p, tunnel["server"])
        if tr:
            outbound["transport"] = tr
    elif kind == "vmess":
        vm = tunnel["vmess"]
        outbound = {
            "type": "vmess",
            "tag": "proxy",
            "server": vm.get("add", ""),
            "server_port": int(vm.get("port", 443)),
            "uuid": vm.get("id", ""),
            "security": vm.get("scy") or "auto",
            "alter_id": int(vm.get("aid") or 0),
        }
        if _vmess_tls_enabled(vm):
            outbound["tls"] = {"enabled": True, "server_name": vm.get("sni") or vm.get("host") or vm.get("add", "")}
        tr = _build_sing_box_transport(vm.get("net") or "tcp", vm, vm.get("add", ""))
        if tr:
            outbound["transport"] = tr
    elif kind == "trojan":
        p = tunnel.get("params") or {}
        tls_obj = {"enabled": True, "server_name": p.get("sni") or tunnel["server"]}
        if p.get("fp"):
            tls_obj["utls"] = {"enabled": True, "fingerprint": p["fp"]}
        outbound = {
            "type": "trojan",
            "tag": "proxy",
            "server": tunnel["server"],
            "server_port": int(tunnel["port"]),
            "password": tunnel["password"],
            "tls": tls_obj,
        }
        tr = _build_sing_box_transport(p.get("type") or "tcp", p, tunnel["server"])
        if tr:
            outbound["transport"] = tr
    elif kind == "shadowsocks":
        outbound = {
            "type": "shadowsocks",
            "tag": "proxy",
            "server": tunnel["server"],
            "server_port": int(tunnel["port"]),
            "method": tunnel["method"],
            "password": tunnel["password"],
        }
    elif kind == "json":
        cfg = json.loads(json.dumps(tunnel["json_config"]))
        cfg["inbounds"] = [{"type": "mixed", "tag": "mixed-in", "listen": "127.0.0.1", "listen_port": local_port}]
        return cfg
    else:
        raise ValueError(f"Cannot build sing-box config for kind '{kind}'")

    return {
        "log": {"level": "warn"},
        "inbounds": [{"type": "mixed", "tag": "mixed-in", "listen": "127.0.0.1", "listen_port": local_port}],
        "outbounds": [outbound, {"type": "direct", "tag": "direct"}],
        "route": {"final": "proxy"},
    }


def _build_xray_config(tunnel: Dict[str, Any], local_port: int) -> Dict[str, Any]:
    kind = tunnel["kind"]
    if kind == "json":
        cfg = json.loads(json.dumps(tunnel["json_config"]))
        cfg["inbounds"] = [{"listen": "127.0.0.1", "port": local_port, "protocol": "http", "settings": {"allowTransparent": False}}]
        return cfg

    outbound: Dict[str, Any]
    if kind == "vless":
        p = tunnel.get("params") or {}
        user = {"id": tunnel["uuid"], "encryption": p.get("encryption") or "none"}
        if p.get("flow"):
            user["flow"] = p["flow"]
        stream: Dict[str, Any] = {"network": p.get("type") or "tcp", "security": p.get("security") or "none"}
        if stream["security"] == "tls":
            stream["tlsSettings"] = {"serverName": p.get("sni") or tunnel["server"]}
        elif stream["security"] == "reality":
            stream["realitySettings"] = {
                "serverName": p.get("sni") or tunnel["server"],
                "fingerprint": p.get("fp") or "chrome",
                "publicKey": p.get("pbk") or "",
                "shortId": p.get("sid") or "",
            }
        if stream["network"] == "ws":
            stream["wsSettings"] = {"path": p.get("path") or "/", "headers": {"Host": p.get("host") or tunnel["server"]}}
        outbound = {
            "protocol": "vless",
            "settings": {"vnext": [{"address": tunnel["server"], "port": int(tunnel["port"]), "users": [user]}]},
            "streamSettings": stream,
        }
    elif kind == "vmess":
        vm = tunnel["vmess"]
        stream = {"network": vm.get("net") or "tcp", "security": "tls" if _vmess_tls_enabled(vm) else "none"}
        if stream["security"] == "tls":
            stream["tlsSettings"] = {"serverName": vm.get("sni") or vm.get("host") or vm.get("add", "")}
        if stream["network"] == "ws":
            stream["wsSettings"] = {"path": vm.get("path") or "/", "headers": {"Host": vm.get("host") or vm.get("add", "")}}
        outbound = {
            "protocol": "vmess",
            "settings": {"vnext": [{"address": vm.get("add", ""), "port": int(vm.get("port", 443)), "users": [{"id": vm.get("id", ""), "alterId": int(vm.get("aid") or 0), "security": vm.get("scy") or "auto"}]}]},
            "streamSettings": stream,
        }
    elif kind == "trojan":
        p = tunnel.get("params") or {}
        net = (p.get("type") or "tcp").lower()
        tls_settings: Dict[str, Any] = {"serverName": p.get("sni") or tunnel["server"]}
        if p.get("fp"):
            tls_settings["fingerprint"] = p["fp"]
        stream = {"network": net, "security": "tls", "tlsSettings": tls_settings}
        if net == "ws":
            stream["wsSettings"] = {"path": p.get("path") or "/", "headers": {"Host": p.get("host") or tunnel["server"]}}
        elif net == "grpc":
            stream["grpcSettings"] = {"serviceName": p.get("serviceName") or ""}
        outbound = {
            "protocol": "trojan",
            "settings": {"servers": [{"address": tunnel["server"], "port": int(tunnel["port"]), "password": tunnel["password"]}]},
            "streamSettings": stream,
        }
    elif kind == "shadowsocks":
        outbound = {
            "protocol": "shadowsocks",
            "settings": {"servers": [{"address": tunnel["server"], "port": int(tunnel["port"]), "method": tunnel["method"], "password": tunnel["password"]}]},
        }
    else:
        raise ValueError(f"Xray does not support '{kind}' directly; install sing-box.")

    return {
        "log": {"loglevel": "warning"},
        "inbounds": [{"listen": "127.0.0.1", "port": local_port, "protocol": "http"}],
        "outbounds": [outbound],
    }


def list_tunnels() -> Dict[str, Any]:
    st = load_state()
    tunnels = list(st.get("tunnels") or [])
    engines = detect_tunnel_engines()
    with _RUNTIME_LOCK:
        for t in tunnels:
            tid = t["id"]
            if tid in _ACTIVE_BRIDGES and _ACTIVE_BRIDGES[tid].get("running"):
                t["running"] = True
                t["local_proxy_url"] = f"http://127.0.0.1:{_ACTIVE_BRIDGES[tid]['port']}"
            elif tid in _ACTIVE_PROCS and _ACTIVE_PROCS[tid]["proc"].poll() is None:
                t["running"] = True
                p = _ACTIVE_PROCS[tid].get("port")
                t["local_proxy_url"] = f"http://127.0.0.1:{p}" if p else None
            else:
                t["running"] = False
                t["local_proxy_url"] = None
    return {
        "tunnels": tunnels,
        "default_tunnel_id": st.get("default_tunnel_id"),
        "engines": engines,
    }


def add_tunnel(raw_input: str, name: Optional[str] = None) -> Dict[str, Any]:
    parsed = parse_tunnel_input(raw_input, name=name)
    update_state(lambda s: s.setdefault("tunnels", []).append(parsed))
    return {"ok": True, "id": parsed["id"], "tunnel": parsed}


def delete_tunnel(tunnel_id: str) -> Dict[str, Any]:
    stop_tunnel(tunnel_id)
    existed = {"val": False}
    def _rm(s: Dict[str, Any]) -> None:
        before = s.get("tunnels") or []
        after = [t for t in before if t.get("id") != tunnel_id]
        existed["val"] = len(after) < len(before)
        s["tunnels"] = after
        if s.get("default_tunnel_id") == tunnel_id:
            s["default_tunnel_id"] = None
        for meta in (s.get("profiles_meta") or {}).values():
            if meta.get("tunnel_id") == tunnel_id:
                meta["tunnel_id"] = None
    update_state(_rm)
    return {"ok": existed["val"], "deleted": tunnel_id}


def set_default_tunnel(tunnel_id: Optional[str]) -> Dict[str, Any]:
    update_state(lambda s: s.__setitem__("default_tunnel_id", tunnel_id or None))
    return {"ok": True, "default_tunnel_id": tunnel_id or None}


def _launch_proxy_engine(
    tunnel_id: str,
    engine_name: str,
    exe_path: str,
    cfg: Dict[str, Any],
    local_port: int,
) -> Dict[str, Any]:
    """Start sing-box/xray with continuous stderr draining so pipe buffers never deadlock."""
    cfg_file = _tunnels_dir() / f"{tunnel_id}.json"
    cfg_file.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    proc = subprocess.Popen(
        [exe_path, "run", "-c", str(cfg_file)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        creationflags=_hidden_flags(),
    )
    err_lines: deque[str] = deque(maxlen=40)

    def _drain_stderr() -> None:
        assert proc.stderr is not None
        try:
            for raw_line in proc.stderr:
                txt = raw_line.decode("utf-8", errors="ignore").rstrip()
                if txt:
                    err_lines.append(txt)
        except Exception:
            pass
        finally:
            try:
                proc.stderr.close()
            except OSError:
                pass

    drain_t = threading.Thread(target=_drain_stderr, daemon=True)
    drain_t.start()

    try:
        proc.wait(timeout=0.4)
        drain_t.join(timeout=0.3)
        raise RuntimeError(f"{engine_name} failed to start: {' | '.join(err_lines)}")
    except subprocess.TimeoutExpired:
        pass

    _ACTIVE_PROCS[tunnel_id] = {"proc": proc, "port": local_port, "engine": engine_name}
    return {"ok": True, "id": tunnel_id, "local_proxy_url": f"http://127.0.0.1:{local_port}", "mode": engine_name}


def start_tunnel(tunnel_id: str) -> Dict[str, Any]:
    st = load_state()
    tunnel = next((t for t in (st.get("tunnels") or []) if t.get("id") == tunnel_id), None)
    if not tunnel:
        raise FileNotFoundError(f"Tunnel '{tunnel_id}' not found.")

    kind = tunnel["kind"]
    if kind == "http":
        return {"ok": True, "id": tunnel_id, "local_proxy_url": tunnel["url"], "mode": "direct-http"}

    if kind == "socks5":
        port = start_socks_bridge(tunnel_id, tunnel)
        return {"ok": True, "id": tunnel_id, "local_proxy_url": f"http://127.0.0.1:{port}", "mode": "python-socks5-bridge"}

    engines = detect_tunnel_engines()
    with _RUNTIME_LOCK:
        existing = _ACTIVE_PROCS.get(tunnel_id)
        if existing and existing["proc"].poll() is None:
            p = existing.get("port")
            return {"ok": True, "id": tunnel_id, "local_proxy_url": f"http://127.0.0.1:{p}" if p else None, "mode": existing["engine"]}

        if kind == "openvpn":
            if not engines["openvpn"]["installed"]:
                raise RuntimeError("OpenVPN binary not found. Install OpenVPN and ensure 'openvpn' is in PATH.")
            ovpn_file = _tunnels_dir() / f"{tunnel_id}.ovpn"
            ovpn_file.write_text(tunnel["raw_ovpn"], encoding="utf-8")
            proc = subprocess.Popen(
                [engines["openvpn"]["path"], "--config", str(ovpn_file)],
                creationflags=_hidden_flags(),
            )
            _ACTIVE_PROCS[tunnel_id] = {"proc": proc, "port": None, "engine": "openvpn"}
            return {"ok": True, "id": tunnel_id, "local_proxy_url": None, "mode": "system-openvpn", "note": "System VPN started (requires admin/root for TUN)."}

        local_port = _find_free_port()

        # Prefer sing-box (handles VLESS, VMess, Trojan, SS, and WireGuard user-space!)
        if engines["sing_box"]["installed"]:
            cfg = _build_sing_box_config(tunnel, local_port)
            return _launch_proxy_engine(tunnel_id, "sing-box", engines["sing_box"]["path"], cfg, local_port)

        if engines["xray"]["installed"] and kind != "wireguard":
            cfg = _build_xray_config(tunnel, local_port)
            return _launch_proxy_engine(tunnel_id, "xray", engines["xray"]["path"], cfg, local_port)

        if kind == "wireguard" and engines["wireguard"]["installed"]:
            wg_file = _tunnels_dir() / f"{tunnel_id}.conf"
            wg_file.write_text(tunnel["wireguard"]["raw_conf"], encoding="utf-8")
            if get_platform() == "windows":
                subprocess.run([engines["wireguard"]["path"], "/installtunnelservice", str(wg_file)], capture_output=True, creationflags=_hidden_flags())
            else:
                subprocess.run([engines["wireguard"]["path"], "up", str(wg_file)], capture_output=True)
            return {"ok": True, "id": tunnel_id, "local_proxy_url": None, "mode": "system-wireguard"}

        raise RuntimeError(
            f"No engine available for '{kind}'. Install 'sing-box' (supports V2Ray + user-space WireGuard) or 'xray' on PATH or in {get_wing_data_dir() / 'bin'}."
        )


def stop_tunnel(tunnel_id: str) -> Dict[str, Any]:
    stop_socks_bridge(tunnel_id)
    with _RUNTIME_LOCK:
        item = _ACTIVE_PROCS.pop(tunnel_id, None)
        if item and item["proc"].poll() is None:
            item["proc"].terminate()
            try:
                item["proc"].wait(timeout=3)
            except subprocess.TimeoutExpired:
                item["proc"].kill()
    return {"ok": True, "stopped": tunnel_id}


def stop_all_tunnels() -> None:
    with _RUNTIME_LOCK:
        ids = list(_ACTIVE_BRIDGES.keys()) + list(_ACTIVE_PROCS.keys())
    for tid in set(ids):
        stop_tunnel(tid)


atexit.register(stop_all_tunnels)


def resolve_proxy_for_profile(profile_name: str) -> Optional[str]:
    """Return effective HTTP proxy URL for a profile (explicit proxy_url -> assigned tunnel -> default tunnel)."""
    st = load_state()
    meta = (st.get("profiles_meta") or {}).get(profile_name) or {}
    if meta.get("proxy_url") and str(meta["proxy_url"]).strip():
        return str(meta["proxy_url"]).strip()

    tid_meta = meta.get("tunnel_id")
    if tid_meta in ("__none__", "direct"):
        return None

    tid = tid_meta or st.get("default_tunnel_id")
    if not tid:
        return None
    res = start_tunnel(tid)
    return res.get("local_proxy_url")


def _persist_tunnel_test(tunnel_id: str, result: Dict[str, Any]) -> None:
    def _save(s: Dict[str, Any]) -> None:
        for t in (s.get("tunnels") or []):
            if t.get("id") == tunnel_id:
                t["last_test"] = result
    update_state(_save)


def test_tunnel(tunnel_id: str, timeout: float = 5.0) -> Dict[str, Any]:
    px = None
    try:
        started = start_tunnel(tunnel_id)
        px = started.get("local_proxy_url")
        if not px:
            res = {
                "ok": False,
                "id": tunnel_id,
                "local_proxy_url": None,
                "error": "System TUN mode has no isolated local proxy; verify OS adapter or install sing-box for per-profile routing.",
            }
            _persist_tunnel_test(tunnel_id, res)
            return res

        opener = urllib.request.build_opener(urllib.request.ProxyHandler({"http": px, "https": px}))
        t0 = time.perf_counter()
        req = urllib.request.Request("https://accounts.google.com/generate_204", headers={"User-Agent": "AntigravityWing/0.1"})
        with opener.open(req, timeout=timeout) as r:
            latency_ms = int((time.perf_counter() - t0) * 1000)
            google_ok = r.status in (200, 204, 301, 302)
    except Exception as exc:
        err_res = {"ok": False, "id": tunnel_id, "local_proxy_url": px, "error": str(exc)}
        _persist_tunnel_test(tunnel_id, err_res)
        return err_res

    public_ip, country = None, None
    try:
        ip_req = urllib.request.Request("https://ipapi.co/json/", headers={"User-Agent": "AntigravityWing/0.1"})
        with opener.open(ip_req, timeout=timeout) as r:
            info = json.loads(r.read().decode("utf-8"))
            public_ip = info.get("ip")
            country = info.get("country_name") or info.get("country")
    except Exception:
        pass

    ok_res = {
        "ok": google_ok,
        "id": tunnel_id,
        "local_proxy_url": px,
        "latency_ms": latency_ms,
        "public_ip": public_ip,
        "country": country,
    }
    _persist_tunnel_test(tunnel_id, ok_res)
    return ok_res
