"""Lightweight Windows System Tray controller for Antigravity Wing (zero external Python deps)."""

from __future__ import annotations

import os
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent


def _is_server_alive(port: int = 20129) -> bool:
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/health", timeout=1.5) as r:
            return r.status == 200
    except Exception:
        return False


def launch_tray(port: int = 20129) -> None:
    if os.name != "nt":
        print("System Tray helper is currently Windows-only. Starting server...")
        subprocess.run([sys.executable, str(ROOT_DIR / "server.py"), "--port", str(port)])
        return

    server_proc = None
    if not _is_server_alive(port):
        server_proc = subprocess.Popen(
            [sys.executable, str(ROOT_DIR / "server.py"), "--port", str(port), "--no-browser"],
            cwd=str(ROOT_DIR),
            creationflags=subprocess.CREATE_NO_WINDOW,
        )

    url = f"http://127.0.0.1:{port}"
    ps_tray = rf"""
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing

$icon = [System.Drawing.SystemIcons]::Application
$tray = New-Object System.Windows.Forms.NotifyIcon
$tray.Icon = $icon
$tray.Text = "Antigravity Wing"
$tray.Visible = $true

$menu = New-Object System.Windows.Forms.ContextMenuStrip

$miOpen = $menu.Items.Add("Open Antigravity Wing")
$miOpen.Add_Click({{ Start-Process "{url}" }})

$miBest = $menu.Items.Add("Switch: Best Quota")
$miBest.Add_Click({{
  try {{
    Invoke-RestMethod -Method Post -Uri "{url}/api/switch" -ContentType "application/json" -Body '{{"strategy":"best-quota"}}' | Out-Null
  }} catch {{}}
}})

$miRR = $menu.Items.Add("Switch: Next (Round-Robin)")
$miRR.Add_Click({{
  try {{
    Invoke-RestMethod -Method Post -Uri "{url}/api/switch" -ContentType "application/json" -Body '{{"strategy":"round-robin"}}' | Out-Null
  }} catch {{}}
}})

$miRefresh = $menu.Items.Add("Refresh Due Quotas")
$miRefresh.Add_Click({{
  try {{
    Invoke-RestMethod -Method Post -Uri "{url}/api/quota/refresh-due" -ContentType "application/json" -Body '{{}}' | Out-Null
    $tray.ShowBalloonTip(2500, "Antigravity Wing", "Due quotas refreshed.", [System.Windows.Forms.ToolTipIcon]::Info)
  }} catch {{}}
}})

$menu.Items.Add("-") | Out-Null
$miExit = $menu.Items.Add("Exit")
$miExit.Add_Click({{
  $tray.Visible = $false
  $tray.Dispose()
  [System.Windows.Forms.Application]::Exit()
}})

$tray.ContextMenuStrip = $menu
$tray.Add_DoubleClick({{ Start-Process "{url}" }})
$tray.ShowBalloonTip(3000, "Antigravity Wing", "Running in System Tray. Double-click to open.", [System.Windows.Forms.ToolTipIcon]::Info)
[System.Windows.Forms.Application]::Run()
"""
    try:
        subprocess.run(
            ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-STA", "-Command", ps_tray],
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
    finally:
        if server_proc and server_proc.poll() is None:
            server_proc.terminate()


if __name__ == "__main__":
    launch_tray()
