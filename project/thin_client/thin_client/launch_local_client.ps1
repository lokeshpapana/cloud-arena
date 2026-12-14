
#!/usr/bin/env pwsh
<#
.SYNOPSIS
Launch Cloud Arena game client in LOCAL TEST MODE.
.DESCRIPTION
Launches the Godot game client using the local proxy on port 10000
and the local Godot server on port 10001.
#>

$ErrorActionPreference = "Stop"

Write-Host ""
Write-Host "====================================================" -ForegroundColor Cyan
Write-Host "       CLOUD ARENA - LOCAL CLIENT LAUNCHER" -ForegroundColor Cyan
Write-Host "====================================================" -ForegroundColor Cyan
Write-Host ""

# Configuration
$GODOT_EXE = ".\Godot_v4.7-stable_win64.exe\Godot_v4.7-stable_win64.exe"
$PROJECT_PATH = ".\godot"
$LOCAL_FLAG = "--local"

# Check Godot executable
Write-Host "Checking Godot executable..." -ForegroundColor Green

if (-not (Test-Path $GODOT_EXE)) {
    Write-Host "ERROR: Godot executable not found:" -ForegroundColor Red
    Write-Host $GODOT_EXE
    Write-Host "Run this script from the Cloud Arena project root."
    exit 1
}

# Check project folder
if (-not (Test-Path $PROJECT_PATH)) {
    Write-Host "ERROR: Godot project folder not found: $PROJECT_PATH" -ForegroundColor Red
    exit 1
}

Write-Host "Godot executable found." -ForegroundColor Green
Write-Host "Godot project folder found." -ForegroundColor Green
Write-Host ""

# Check local infrastructure
Write-Host "Checking local servers..." -ForegroundColor Green

$proxy = Test-NetConnection 127.0.0.1 -Port 10000 -WarningAction SilentlyContinue
$server = Test-NetConnection 127.0.0.1 -Port 10001 -WarningAction SilentlyContinue

if ($proxy.TcpTestSucceeded) {
    Write-Host "Proxy: RUNNING (port 10000)" -ForegroundColor Green
} else {
    Write-Host "WARNING: Proxy not detected on port 10000." -ForegroundColor Yellow
}

if ($server.TcpTestSucceeded) {
    Write-Host "Godot server: RUNNING (port 10001)" -ForegroundColor Green
} else {
    Write-Host "WARNING: Godot server not detected on port 10001." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Launching Godot client in local mode..." -ForegroundColor Green
Write-Host ""

# Launch client
try {
    & $GODOT_EXE --path $PROJECT_PATH $LOCAL_FLAG

    if ($LASTEXITCODE -ne 0) {
        Write-Host "Godot exited with code: $LASTEXITCODE" -ForegroundColor Red
    }
}
catch {
    Write-Host "ERROR: Failed to launch Godot." -ForegroundColor Red
    Write-Host $_.Exception.Message
    exit 1
}
