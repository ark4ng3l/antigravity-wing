const vscode = require("vscode");
const http = require("http");

function getConfig() {
  const cfg = vscode.workspace.getConfiguration("antigravityWing");
  return {
    serverUrl: (cfg.get("serverUrl") || "http://127.0.0.1:20129").replace(/\/+$/, ""),
    defaultTarget: cfg.get("defaultTarget") || "auto",
    pollMs: Math.max(15, Number(cfg.get("pollIntervalSeconds") || 60)) * 1000,
  };
}

function detectCurrentProfile() {
  const up = process.env.USERPROFILE || process.env.HOME || "";
  const parts = up.split(/[\\/]/);
  const idx = parts.findIndex((p) => p.toLowerCase() === "antigravityprofiles");
  if (idx >= 0 && parts[idx + 1]) return parts[idx + 1];
  return "Default";
}

function getCurrentWorkspacePath() {
  const folders = vscode.workspace.workspaceFolders;
  return folders && folders.length > 0 ? folders[0].uri.fsPath : null;
}

function requestJson(method, urlPath, body = null) {
  const { serverUrl } = getConfig();
  return new Promise((resolve, reject) => {
    const parsed = new URL(serverUrl + urlPath);
    const payload = body ? JSON.stringify(body) : null;
    const req = http.request(
      {
        hostname: parsed.hostname,
        port: parsed.port,
        path: parsed.pathname + parsed.search,
        method,
        headers: payload
          ? { "Content-Type": "application/json", "Content-Length": Buffer.byteLength(payload) }
          : {},
        timeout: 15000,
      },
      (res) => {
        let data = "";
        res.on("data", (chunk) => (data += chunk));
        res.on("end", () => {
          try {
            const json = JSON.parse(data || "{}");
            if (res.statusCode >= 400 || json.ok === false) {
              reject(new Error(json.error || `HTTP ${res.statusCode}`));
            } else {
              resolve(json);
            }
          } catch (e) {
            reject(e);
          }
        });
      }
    );
    req.on("error", reject);
    req.on("timeout", () => {
      req.destroy();
      reject(new Error("Antigravity Wing server timed out"));
    });
    if (payload) req.write(payload);
    req.end();
  });
}

function escHtml(str) {
  return String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function renderSidebarHtml(data, currentProfile) {
  const profiles = data?.profiles || [];
  const cards = profiles
    .map((p) => {
      const sm = p.quota?.summary || {};
      const h5 = sm.five_hour_percent != null ? `${sm.five_hour_percent}%` : "--";
      const wk = sm.weekly_percent != null ? `${sm.weekly_percent}%` : "--";
      const isCur = p.name.toLowerCase() === currentProfile.toLowerCase();
      return `
        <div class="card ${isCur ? "active" : ""}">
          <div class="row">
            <strong>${escHtml(p.meta?.label || p.name)}${isCur ? " (Active)" : ""}</strong>
            <span class="badge">${escHtml(p.health || "unknown")}</span>
          </div>
          <div class="email">${escHtml(p.email || "not signed in")}</div>
          <div class="row metrics">
            <span>5h: <b>${escHtml(h5)}</b></span>
            <span>Weekly: <b>${escHtml(wk)}</b></span>
          </div>
          <div class="actions">
            <button data-action="switch" data-profile="${escHtml(p.name)}">Switch</button>
            <button data-action="switch-chat" data-profile="${escHtml(p.name)}">Switch + Chat</button>
          </div>
        </div>`;
    })
    .join("");

  return `<!DOCTYPE html>
<html><head><style>
  body { font-family: var(--vscode-font-family); color: var(--vscode-foreground); padding: 10px; font-size: 12px; }
  .top { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 10px; }
  button { background: var(--vscode-button-background); color: var(--vscode-button-foreground); border: none; padding: 5px 8px; border-radius: 4px; cursor: pointer; font-size: 11px; }
  button:hover { background: var(--vscode-button-hoverBackground); }
  .card { border: 1px solid var(--vscode-panel-border); border-radius: 6px; padding: 8px; margin-bottom: 8px; }
  .card.active { border-color: var(--vscode-focusBorder); }
  .row { display: flex; justify-content: space-between; align-items: center; gap: 6px; }
  .email { opacity: 0.8; font-size: 11px; margin: 3px 0; word-break: break-all; }
  .metrics { margin: 5px 0; }
  .actions { display: flex; gap: 6px; margin-top: 6px; }
  .badge { font-size: 10px; opacity: 0.75; }
</style></head><body>
  <div class="top">
    <button data-action="best">Best Quota</button>
    <button data-action="rr">Next (RR)</button>
    <button data-action="refresh">Refresh</button>
    <button data-action="dashboard">Web UI</button>
  </div>
  ${cards || "<p>Start Antigravity Wing server to see profiles.</p>"}
  <script>
    const vscode = acquireVsCodeApi();
    function post(type, payload) { vscode.postMessage({ type, payload }); }
    document.addEventListener("click", (e) => {
      const btn = e.target.closest("button[data-action]");
      if (!btn) return;
      const act = btn.dataset.action;
      const target_profile = btn.dataset.profile;
      if (act === "switch") post("switch", { target_profile });
      else if (act === "switch-chat") post("switch", { target_profile, carry_last_convo: true });
      else if (act === "best") post("switch", { strategy: "best-quota" });
      else if (act === "rr") post("switch", { strategy: "round-robin" });
      else if (act === "refresh") post("refresh");
      else if (act === "dashboard") post("dashboard");
    });
  </script>
</body></html>`;
}

function activate(context) {
  const currentProfile = detectCurrentProfile();
  const statusItem = vscode.window.createStatusBarItem(vscode.StatusBarAlignment.Right, 100);
  statusItem.command = "antigravityWing.switchMenu";
  statusItem.tooltip = "Antigravity Wing — Click to switch profile or view quotas";
  statusItem.show();
  context.subscriptions.push(statusItem);

  let sidebarView = null;

  async function doSwitch(opts) {
    try {
      const cfg = getConfig();
      const ws = getCurrentWorkspacePath();
      const res = await requestJson("POST", "/api/switch", {
        target_app: cfg.defaultTarget,
        workspace: ws,
        source_profile: currentProfile,
        ...opts,
      });
      vscode.window.showInformationMessage(`Antigravity Wing: Switched to '${res.to}' (${res.reason})`);
      await updateViews();
    } catch (err) {
      vscode.window.showErrorMessage(`Antigravity Wing switch failed: ${err.message}`);
    }
  }

  async function updateViews() {
    try {
      const data = await requestJson("GET", "/api/profiles");
      const me = (data.profiles || []).find((p) => p.name.toLowerCase() === currentProfile.toLowerCase());
      const sm = me?.quota?.summary || {};
      const h5 = sm.five_hour_percent != null ? `${sm.five_hour_percent}%` : "--";
      const wk = sm.weekly_percent != null ? `${sm.weekly_percent}%` : "--";
      statusItem.text = `$(account) ${currentProfile} • 5h:${h5} W:${wk}`;
      statusItem.backgroundColor =
        sm.five_hour_percent != null && sm.five_hour_percent <= 15
          ? new vscode.ThemeColor("statusBarItem.warningBackground")
          : undefined;
      if (sidebarView) {
        sidebarView.webview.html = renderSidebarHtml(data, currentProfile);
      }
    } catch {
      statusItem.text = `$(account) ${currentProfile} (Wing offline)`;
      statusItem.backgroundColor = undefined;
      if (sidebarView) {
        sidebarView.webview.html = renderSidebarHtml({ profiles: [] }, currentProfile);
      }
    }
  }

  const provider = {
    resolveWebviewView(webviewView) {
      sidebarView = webviewView;
      webviewView.webview.options = { enableScripts: true };
      webviewView.webview.onDidReceiveMessage(async (msg) => {
        if (msg.type === "switch") await doSwitch(msg.payload || {});
        if (msg.type === "refresh") await vscode.commands.executeCommand("antigravityWing.refreshQuotas");
        if (msg.type === "dashboard") await vscode.commands.executeCommand("antigravityWing.openDashboard");
      });
      updateViews();
    },
  };
  context.subscriptions.push(vscode.window.registerWebviewViewProvider("antigravityWing.sidebarView", provider));

  context.subscriptions.push(
    vscode.commands.registerCommand("antigravityWing.switchMenu", async () => {
      try {
        const data = await requestJson("GET", "/api/profiles");
        const items = [
          { label: "$(sync) Next Account (Round-Robin)", action: "rr" },
          { label: "$(sparkle) Best Quota Account", action: "best" },
          { label: "$(comment-discussion) Switch to Best & Carry Last Chat", action: "carry" },
          { label: "$(refresh) Refresh Due Quotas", action: "refresh" },
          { label: "$(globe) Open Antigravity Wing Dashboard", action: "web" },
          { label: "Profiles", kind: vscode.QuickPickItemKind.Separator },
          ...(data.profiles || []).map((p) => {
            const sm = p.quota?.summary || {};
            const h5 = sm.five_hour_percent != null ? `5h:${sm.five_hour_percent}%` : "5h:--";
            const wk = sm.weekly_percent != null ? `W:${sm.weekly_percent}%` : "W:--";
            const activeTag = p.name.toLowerCase() === currentProfile.toLowerCase() ? " (current)" : "";
            return {
              label: `$(person) ${p.name}${activeTag}`,
              description: `${p.email || "no email"} • ${h5} | ${wk}`,
              profileName: p.name,
            };
          }),
        ];

        const picked = await vscode.window.showQuickPick(items, {
          placeHolder: `Current: ${currentProfile} — Select profile or routing strategy`,
        });
        if (!picked) return;
        if (picked.action === "rr") return doSwitch({ strategy: "round-robin" });
        if (picked.action === "best") return doSwitch({ strategy: "best-quota" });
        if (picked.action === "carry") return doSwitch({ strategy: "best-quota", carry_last_convo: true });
        if (picked.action === "refresh") return vscode.commands.executeCommand("antigravityWing.refreshQuotas");
        if (picked.action === "web") return vscode.commands.executeCommand("antigravityWing.openDashboard");
        if (picked.profileName) return doSwitch({ target_profile: picked.profileName });
      } catch (err) {
        vscode.window.showErrorMessage(`Cannot reach Antigravity Wing server: ${err.message}`);
      }
    }),
    vscode.commands.registerCommand("antigravityWing.switchRoundRobin", () => doSwitch({ strategy: "round-robin" })),
    vscode.commands.registerCommand("antigravityWing.switchBestQuota", () => doSwitch({ strategy: "best-quota" })),
    vscode.commands.registerCommand("antigravityWing.switchAndCarryChat", () =>
      doSwitch({ strategy: "best-quota", carry_last_convo: true })
    ),
    vscode.commands.registerCommand("antigravityWing.refreshQuotas", async () => {
      try {
        await vscode.window.withProgress(
          { location: vscode.ProgressLocation.Notification, title: "Refreshing due Antigravity quotas..." },
          () => requestJson("POST", "/api/quota/refresh-due", {})
        );
        await updateViews();
      } catch (err) {
        vscode.window.showErrorMessage(`Quota refresh failed: ${err.message}`);
      }
    }),
    vscode.commands.registerCommand("antigravityWing.openDashboard", () => {
      vscode.env.openExternal(vscode.Uri.parse(getConfig().serverUrl));
    })
  );

  updateViews();
  const timer = setInterval(updateViews, getConfig().pollMs);
  context.subscriptions.push({ dispose: () => clearInterval(timer) });
}

function deactivate() {}

module.exports = { activate, deactivate };
