# CloudArena — Stop Services Script
Write-Host "========================================================================" -ForegroundColor Yellow
Write-Host " 🛑 STOPPING CLOUDARENA SERVICES 🛑 " -ForegroundColor Yellow
Write-Host "========================================================================" -ForegroundColor Yellow

docker compose down

Get-Process -Name "*cloudflared*" -ErrorAction SilentlyContinue | Stop-Process -Force
Write-Host "`nAll CloudArena containers and tunnel processes stopped cleanly.`n" -ForegroundColor Green
