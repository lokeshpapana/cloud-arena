# CloudArena — Secure Internet Tunnel Script (Cloudflare Tunnel)
Write-Host "========================================================================" -ForegroundColor Magenta
Write-Host " 🌐 STARTING SECURE CLOUDFLARE INTERNET TUNNEL (WSS/HTTPS) 🌐 " -ForegroundColor Magenta
Write-Host "========================================================================" -ForegroundColor Magenta
Write-Host "Creating public zero-configuration tunnel for remote Android devices..." -ForegroundColor White
Write-Host "Press Ctrl+C to terminate the tunnel at any time.`n" -ForegroundColor Yellow

.\cloudflared.exe tunnel --url http://localhost:8080
