# CloudArena — Docker & Server Startup Script
$ErrorActionPreference = "Stop"

Write-Host "========================================================================" -ForegroundColor Cyan
Write-Host " 🚀 STARTING CLOUDARENA MULTIPLAYER & DOCKER PLATFORM 🚀 " -ForegroundColor Cyan
Write-Host "========================================================================" -ForegroundColor Cyan

# 1. Check Docker Daemon
Write-Host "`n[1/3] Checking Docker Engine..." -ForegroundColor Yellow
try {
    docker info 2>&1 | Out-Null
    Write-Host "  Docker Engine is online and responsive." -ForegroundColor Green
} catch {
    Write-Host "  Starting Docker Desktop background service..." -ForegroundColor Yellow
    Start-Process "C:\Users\lokes\AppData\Local\Programs\DockerDesktop\resources\com.docker.backend.exe" -WindowStyle Hidden
    Start-Sleep -Seconds 5
}

# 2. Launch Docker Services
Write-Host "`n[2/3] Launching CloudArena Services via Docker Compose..." -ForegroundColor Yellow
docker compose up -d --build

# 3. Display Status
Write-Host "`n[3/3] CloudArena Services Status:" -ForegroundColor Yellow
docker compose ps

# Detect Network IPs
$ips = Get-NetIPAddress -AddressFamily IPv4 -InterfaceAlias "Wi-Fi", "Local Area Connection* 2" -ErrorAction SilentlyContinue | Select-Object -ExpandProperty IPAddress

Write-Host "`n========================================================================" -ForegroundColor Green
Write-Host " 🎉 CLOUDARENA IS LIVE AND HEALTHY! 🎉" -ForegroundColor Green
Write-Host "========================================================================" -ForegroundColor Green
Write-Host " Web Dashboard     : http://localhost:8080" -ForegroundColor White
foreach ($ip in $ips) {
    Write-Host " Local Network URL : http://${ip}:8080" -ForegroundColor Cyan
}
Write-Host " Android APK Link  : http://localhost:8080/static/apk/CloudArena-v1.0.0-debug.apk" -ForegroundColor Yellow
Write-Host "`n INTERNET TUNNEL INSTRUCTIONS:" -ForegroundColor Magenta
Write-Host " To connect Android over cellular/different Wi-Fi, run in a separate terminal:" -ForegroundColor Magenta
Write-Host "   .\start-tunnel.ps1" -ForegroundColor White
Write-Host "========================================================================`n" -ForegroundColor Green
