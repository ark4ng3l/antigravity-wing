<div align="center">

# Antigravity Wing

**Unified multi-account manager, quota-aware router, conversation explorer, and IDE switcher for the entire Google Antigravity ecosystem.**

Manage **Antigravity App**, **Antigravity IDE**, and **`agy` CLI** from one clean dark-mode Control Center — with zero external Python dependencies.

[![Version](https://img.shields.io/badge/version-0.2.1-fafafa?style=flat-square&labelColor=18181d)](./VERSION)
[![Python](https://img.shields.io/badge/python-3.11%2B-3b82f6?style=flat-square&labelColor=18181d)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-10b981?style=flat-square&labelColor=18181d)](#installation)
[![License](https://img.shields.io/badge/license-MIT-a1a1aa?style=flat-square&labelColor=18181d)](./LICENSE)

[English](./README.md) • [فارسی (راهنمای کامل)](./docs/README.fa.md) • [Русский](./docs/README.ru.md)

<br/>

<img src="./docs/screenshots/01-accounts.png" alt="Antigravity Wing — Accounts & Quotas Dashboard" width="100%"/>

</div>

---

## Why Antigravity Wing?

Running multiple Google accounts across **Antigravity App**, **Antigravity IDE**, and **`agy` CLI** manually means juggling OS keyring locks, losing track of 5-hour/weekly quotas, and leaving active chat context behind when an account hits its limit.

**Antigravity Wing** solves this in a single lightweight, cross-platform control plane:

- **All Antigravity Surfaces Unified**: Detect, launch, and track **Antigravity App**, **Antigravity IDE**, and **`agy` CLI** independently from one account pool.
- **v2.6+ / v1.5.30+ Auth Isolation**: Handles `jetski-standalone-oauth-token-unified`, keyring-bypass markers, legacy `state.vscdb` token migration, isolated browser/`--no-browser` `agy login`, and per-profile `HTTP_PROXY` / `HTTPS_PROXY`.
- **Multi-Pool Real-Time Quotas**: Queries official `agy usage --json` across all reported pools (*Gemini Models*, *Claude & GPT*, etc.), tracks 5-hour & weekly reset countdowns, estimates burn-rate pace, and runs background `refresh-due` checks.
- **Smart Account Routing**:
  - **Best Quota First** (automatically disqualifies accounts whose weekly balance is `<= threshold%`)
  - **Round-Robin** with automatic cooldown skipping
  - **Earliest Reset** (*Use-It-Or-Lose-It*)
  - **Workspace Bindings** (auto-picked from recent Antigravity workspaces)
- **Context-Preserving Switch (Handoff)**: Optionally carry your latest conversation + `brain/` artifacts (`task.md`, `implementation_plan.md`, `transcript.jsonl`) and generate a handoff note when switching accounts.
- **Global Conversations & Guard**: Search, preview, SQLite-safe copy/fork, export/import `.zip`, scan for orphaned conversations, and inspect 90-day activity heatmaps.
- **Multi-Protocol Tunnels & Proxies**: Built-in pure-Python `SOCKS5 -> HTTP` bridge + support for `vless://`, `vmess://`, `trojan://`, `ss://`, JSON (via user-installed `sing-box`/`xray`), WireGuard `.conf`, and OpenVPN `.ovpn` — with latency/exit-IP checks, a global default tunnel, and per-profile tunnel binding.
- **Zero-Build Web UI + System Tray + IDE Extension + MCP Server**: Use it in your browser, from the Windows System Tray, directly inside the IDE sidebar/status bar, or via MCP tools.
- **Trilingual (English + Persian RTL + Russian)**: Instant switcher between `EN`, `FA` (RTL with `Vazirmatn`), and `RU` (`Русский`).

---

## Screenshots

### 1. Accounts, Multi-Pool Quotas & Smart Recommendations
View 5-hour and weekly quotas per model family, burn-rate pace, running surface indicators, tags/groups, and 1-click launches for **App**, **IDE**, and **CLI**.

![Accounts & Quotas](./docs/screenshots/01-accounts.png)

### 2. Global Conversations Explorer
Search and preview chats across `antigravity`, `antigravity-ide`, and `antigravity-cli`, run **Conversation Guard** for orphaned `.pb`/`.db` files, and copy/fork or export/import `.zip` archives safely.

![Global Conversations](./docs/screenshots/02-conversations.png)

### 3. Storage & 90-Day Usage Analytics
Inspect disk consumption across full/auth-only profiles and templates alongside estimated token activity and a 90-day conversation heatmap.

![Storage & Usage](./docs/screenshots/03-analytics.png)

### 4. Routing Policy, Workspace Bindings & Templates
Configure low-quota thresholds, `ANY`/`ALL` pool evaluation, cache TTL, automatic window closing on switch, folder-to-profile bindings, and reusable templates.

![Policy & Bindings](./docs/screenshots/04-policy.png)

### 5. System Diagnostics, GitHub Release Tracker & 1-Click Integrations
Verify environment health, test standard HTTP proxy latency, track upstream GitHub releases & commits (or pull updates), and install the IDE Extension + MCP Server in one click.

![System & Updates](./docs/screenshots/05-system-updates.png)

### 6. Native Persian (RTL) Mode
Instant switch between English (`EN`), Persian (`FA`, RTL), and Russian (`RU`) from the sidebar toggle.

![Persian RTL View](./docs/screenshots/06-persian-rtl.png)

### 7. Multi-Protocol Tunnels & Proxies
Import `vless://`, `vmess://`, `trojan://`, `ss://`, `socks5://`, `http://`, WireGuard `.conf`, or OpenVPN `.ovpn`, test latency & exit IP, set a global default tunnel, or bind per-profile tunnels.

![Tunnels & Proxies](./docs/screenshots/07-tunnels.png)

### 8. Native Russian Interface (`RU`)
Full Russian UI localization across dashboard controls, pools, status indicators, and modals.

![Russian Interface](./docs/screenshots/08-russian.png)

---

## Installation

### Requirements
- **Python 3.11+** (uses standard library only — zero `pip install` needed)
- **Git** (optional, for cloning and GitHub `git pull` updates)
- At least one installed Antigravity surface (**Antigravity App**, **Antigravity IDE**, or **`agy` CLI**)

### Option 1: Clone & Run Directly (Recommended)

```bash
git clone https://github.com/ark4ng3l/antigravity-wing.git
cd antigravity-wing
```

**Windows:**
- Double-click **`start-wing.bat`** to open the Web Control Center (`http://127.0.0.1:20129`)
- Or double-click **`start-tray.bat`** to run quietly in the Windows System Tray

**macOS / Linux:**
```bash
chmod +x start-wing.sh
./start-wing.sh
```

### Option 2: Install `wing` Command Globally

**Windows (PowerShell):**
```powershell
$env:WING_REPO_URL = "https://github.com/ark4ng3l/antigravity-wing.git"
irm https://raw.githubusercontent.com/ark4ng3l/antigravity-wing/main/install.ps1 | iex
```

**macOS / Linux:**
```bash
WING_REPO_URL="https://github.com/ark4ng3l/antigravity-wing.git" \
  bash -c "$(curl -fsSL https://raw.githubusercontent.com/ark4ng3l/antigravity-wing/main/install.sh)"
```

---

## Usage Guide

### 1. Managing Profiles & Logging In
- **Web UI**: Click **`+ New Profile`** (choose **Full** or **Auth-Only** which shares extensions & settings via symlink/Windows Junction), then open **`···` → `Connect / Login`** to run isolated `agy login` (browser or `--no-browser` URL + code flow).
- **CLI**:
  ```bash
  python wing.py new work-pro --auth-only --shortcut
  python wing.py login work-pro
  python wing.py status
  ```

### 2. Fetching Quotas & Smart Switching
- **Refresh only stale or reset accounts** (`refresh-due` saves ~13s per skipped account):
  ```bash
  python wing.py refresh-due
  ```
- **Switch using Best-Quota, Round-Robin, or Earliest-Reset** (and carry your latest chat + open your workspace):
  ```bash
  python wing.py switch --strategy best-quota --target app --workspace /path/to/project --carry-convo
  python wing.py switch --strategy round-robin
  ```

### 3. In-IDE Switcher Extension & MCP Server
Install the bundled VS Code / Antigravity IDE extension and register `mcp_server.py` into `~/.gemini/config/mcp_config.json` in one click from **System & Updates → Install IDE Extension & MCP**, or via CLI:
```bash
python wing.py install-integrations
```
Once installed:
- The **Status Bar** displays your active profile and live `5h` / `Weekly` percentages.
- The **Antigravity Wing** Activity Bar icon opens the **Sidebar Panel** with 1-click **Best Quota**, **Round-Robin**, **Switch + Chat**, and **Refresh**.
- AI agents inside Antigravity App, IDE, and `agy` CLI gain MCP tools (`list_profiles_and_quotas`, `switch_account_profile`, `copy_conversation`, `check_github_versions`, etc.).

### 4. Tunnels, VPN & Proxies
Manage network routing from the **Tunnels & Proxies** tab or via `wing tunnels`:
- **Built-in (no extra installs):** Standard `http://` / `https://` proxies and `socks5://` / `socks5h://` proxies (bridged automatically to local `http://127.0.0.1:<port>` for Electron/IDE/CLI tools).
- **V2Ray / Xray / Sing-Box (`vless://`, `vmess://`, `trojan://`, `ss://`, JSON):** Powered by user-installed [`sing-box`](https://github.com/SagerNet/sing-box) (recommended) or [`xray`](https://github.com/XTLS/Xray-core) placed on `PATH` or `~/.antigravity-wing/bin/`.
- **WireGuard (`.conf`) & OpenVPN (`.ovpn`):** WireGuard runs in user-space when `sing-box` is available (no admin/root TUN needed) or via system `wireguard`/`wg-quick`; `.ovpn` runs via system `openvpn`.
- **Global & Per-Profile Assignment:** Set a global default tunnel or bind each profile to its own tunnel (or `Direct` to bypass the global default) inside **Edit Profile**.

```bash
python wing.py tunnels list
python wing.py tunnels add "socks5://127.0.0.1:1080" --name local-socks
python wing.py tunnels add ./wg-node.conf --name germany-wg
python wing.py tunnels test <tunnel_id>
python wing.py tunnels default <tunnel_id>
```

### 5. CLI Quick Reference

| Command | Description |
|---|---|
| `python wing.py server` | Start the local HTTP API (`127.0.0.1:20129`) & Web UI |
| `python wing.py tray` | Launch Windows System Tray mode |
| `python wing.py status` | List all profiles, health, running surfaces, and cached quotas |
| `python wing.py refresh-due` | Refresh only stale or past-reset account quotas |
| `python wing.py quota [profile]` | Fetch live `agy usage --json` quota for one or all profiles |
| `python wing.py switch [flags]` | Route and switch (`--strategy`, `--target`, `--workspace`, `--carry-convo`) |
| `python wing.py launch <name>` | Launch a profile on `app`, `ide`, or `cli` |
| `python wing.py new <name>` | Create profile (`--auth-only`, `--from-template`, `--shortcut`) |
| `python wing.py rename <old> <new>` | Rename profile and migrate metadata/bindings |
| `python wing.py clone <src> <dest>` | Clone an existing profile |
| `python wing.py delete <name>` | Soft-delete profile to recovery bin (`--hard` to purge) |
| `python wing.py restore <folder>` | Restore a soft-deleted profile |
| `python wing.py export / import` | Pack or restore portable `.zip` profile archives |
| `python wing.py convo <action>` | `list`, `copy`, `export`, `import`, or `orphans` |
| `python wing.py doctor / network` | Run system health or proxy connectivity diagnostics |
| `python wing.py tunnels <action>` | `list`, `add`, `start`, `stop`, `test`, `default`, `delete` |
| `python wing.py version --check` | Check local versions and GitHub releases/commits |
| `python wing.py completion` | Generate `powershell`, `bash`, or `zsh` autocomplete script |

---

## Architecture

```text
antigravity-wing/
├── core/                  # Pure Python 3.11+ cross-platform engine
│   ├── paths.py           # OS & App/IDE/CLI surface discovery (Win/macOS/Linux)
│   ├── state.py           # Cross-process locked state.json store
│   ├── auth.py            # v2.6+/-unified isolation, legacy migration, agy login, proxy env
│   ├── quota.py           # Multi-pool agy usage --json parser, burn-rate, due refresh
│   ├── router.py          # Best-Quota, Round-Robin, Earliest-Reset, Handoff, Diagnostics
│   ├── conversations.py   # Cross-surface explorer, SQLite backup copy, Guard, Heatmap
│   ├── profiles.py        # Lifecycle, Junctions, OS shortcuts, Extension/MCP installer
│   ├── tunnels.py         # Multi-protocol proxy/V2Ray/WireGuard/OpenVPN tunnel manager
│   └── updater.py         # GitHub release/commit tracker & safe git pull
├── ui/                    # Zero-build Obsidian dark-mode Web UI (EN / فارسی RTL / Русский)
├── ide-extension/         # VS Code / Antigravity extension (Status Bar + Sidebar Webview)
├── server.py              # Local API (127.0.0.1:20129) + Background Quota Scheduler
├── mcp_server.py          # Pure Python MCP stdio server
├── tray.py                # Windows System Tray helper
├── wing.py                # Unified CLI entrypoint
└── tests/test_wing.py     # Cross-platform unit & integration tests
```

---

## Cross-Platform Support

| Platform | User Data Path | Shortcuts | Notifications |
|---|---|---|---|
| **Windows** | `AppData\Roaming\Antigravity*` | Start Menu `.lnk` | WinForms Balloon / System Tray |
| **macOS** | `Library/Application Support/Antigravity*` | `~/Applications/*.app` bundle | `osascript` notification & Terminal |
| **Linux** | `~/.config/Antigravity*` (`XDG_*` isolated) | `~/.local/share/applications/*.desktop` | `notify-send` & auto terminal |

---

## Account Safety & Disclaimer

> [!WARNING]
> **Local isolation does not guarantee immunity from account restrictions.**
> Antigravity Wing isolates local credentials, `--user-data-dir` / `XDG_*` storage, and per-profile proxy environment variables on your machine. It cannot alter server-side Google policies, rate limits, or Terms of Service enforcement. Use multi-account workflows responsibly (e.g., separating legitimate personal, work, or client workspaces).

To minimize accidental rate-limiting or automated security flags:

1. **Assign dedicated proxies/tunnels per account:** Use **Tunnels & Proxies** (or each profile's `proxy_url`) and test outbound connectivity before signing in. Prefer consistent, trusted IPs rather than rapidly rotating shared datacenter endpoints.
2. **Avoid aggressive background quota polling:** Keep **Background Refresh** at **`15+` minutes** and **Max Cache Age** at **`1800` seconds** (the background scheduler automatically skips disabled and unsigned profiles and staggers requests gently).
3. **Avoid concurrent or rapid-fire logins:** Verify your active IP/proxy before opening browser OAuth, avoid logging in/out repeatedly from the same IP in a short window, and enable **Close previous window on switch** if you want to prevent overlapping active sessions.
4. **Stay within fair-use limits & Terms of Service:** Never attempt to automate ToS violations or circumvent platform limits.

---

## Support / Donate

If **Antigravity Wing** saves you time, you can support its ongoing development:

- **Iranian Bank Card:** `6219-8619-0388-5910` — **محمد پارسا شاه حسینی**
- You can also configure custom links or crypto addresses in [`donate.json`](./donate.json) and [`.github/FUNDING.yml`](./.github/FUNDING.yml).

---

## Credits & Sources

**Antigravity Wing** was built from the ground up in pure Python 3.11+ by researching and unifying the best ideas across the open-source Antigravity & AI-routing community:

| Repository | Contribution / Inspiration |
|---|---|
| [`saur8bh/multigravityide-pro`](https://github.com/saur8bh/multigravityide-pro) | Isolated profile directories, `--user-data-dir` launcher architecture, Auth-Only symlink/junction sharing |
| [`Pulkit7070/multigravity-pro`](https://github.com/Pulkit7070/multigravity-pro) | Windows launcher shortcuts, recovery bin, and profile lifecycle management |
| [`sujitagarwal/multigravity-cli`](https://github.com/sujitagarwal/multigravity-cli) | Cross-platform CLI workflow and automation ideas |
| [`lbjlaq/Antigravity-Manager`](https://github.com/lbjlaq/Antigravity-Manager) | Multi-account quota dashboards, health/cooldown states, and switching ergonomics |
| [`Draculabo/AntigravityManager`](https://github.com/Draculabo/AntigravityManager) | Account pool cards, grouping, and metadata layout concepts |
| [`erennyuksell/ag-multi-account-switchboard`](https://github.com/erennyuksell/ag-multi-account-switchboard) | Multi-account switchboard UX and IDE status bar awareness |
| [`zcop/agy-cli-manager`](https://github.com/zcop/agy-cli-manager) | `agy` CLI isolation, `--no-browser` login flows, and usage polling |
| [`ZhangNy301/agy-switch`](https://github.com/ZhangNy301/agy-switch) | Fast CLI/IDE switching flows and `v2.6+` / `v1.5.30+` standalone token isolation |
| [`BoyGR/antigravity-account-switcher`](https://github.com/BoyGR/antigravity-account-switcher) | Account switcher workflows for Antigravity IDE |
| [`decolua/9router`](https://github.com/decolua/9router) | Quota-aware routing strategies (Best-Quota, Round-Robin, Earliest-Reset, pool cooldown filtering) |

Optional external tunnel engines supported (user-installed): [`SagerNet/sing-box`](https://github.com/SagerNet/sing-box), [`XTLS/Xray-core`](https://github.com/XTLS/Xray-core), [WireGuard](https://www.wireguard.com/), and [OpenVPN](https://openvpn.net/).

---

## License

Released under the [MIT License](./LICENSE).
