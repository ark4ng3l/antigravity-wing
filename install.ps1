$ErrorActionPreference = "Stop"

$RepoUrl = if ($env:WING_REPO_URL) { $env:WING_REPO_URL } else { "https://github.com/ark4ng3l/antigravity-wing.git" }
$InstallDir = Join-Path $env:USERPROFILE ".antigravity-wing-app"
$BinDir = Join-Path $env:USERPROFILE ".local\bin"

Write-Host "Installing Antigravity Wing..." -ForegroundColor Cyan

if (!(Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Error "Python 3.11+ is required. Install from https://www.python.org/ or 'winget install Python.Python.3.12'"
    exit 1
}

if (Test-Path $InstallDir) {
    if (Test-Path (Join-Path $InstallDir ".git")) {
        git -C $InstallDir pull --ff-only
    }
} else {
    if (Get-Command git -ErrorAction SilentlyContinue) {
        git clone $RepoUrl $InstallDir
    } else {
        Write-Error "Git is required for automatic installation."
        exit 1
    }
}

New-Item -ItemType Directory -Force -Path $BinDir | Out-Null
$ShimPath = Join-Path $BinDir "wing.ps1"
@"
param([Parameter(ValueFromRemainingArguments=`$true)][string[]]`$ArgsList)
& python "$InstallDir\wing.py" @ArgsList
"@ | Set-Content -Path $ShimPath -Encoding UTF8

$CmdShimPath = Join-Path $BinDir "wing.cmd"
@"
@echo off
python "$InstallDir\wing.py" %*
"@ | Set-Content -Path $CmdShimPath -Encoding ASCII

$UserPath = [Environment]::GetEnvironmentVariable("Path", "User")
if ($UserPath -notlike "*$BinDir*") {
    [Environment]::SetEnvironmentVariable("Path", "$UserPath;$BinDir", "User")
    Write-Host "Added $BinDir to User PATH. Restart terminal to use 'wing'." -ForegroundColor Yellow
}

Write-Host "Installed Antigravity Wing to $InstallDir" -ForegroundColor Green
Write-Host "Run: python `"$InstallDir\server.py`" or 'wing server'" -ForegroundColor Green
