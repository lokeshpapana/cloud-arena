# CloudArena Docker Deployment Script (Simplified)
Write-Host "CloudArena Docker Deployment" -ForegroundColor Cyan
Write-Host ""

# Check Docker
Write-Host "[1/5] Checking Docker..." -ForegroundColor Yellow
docker --version
if ($LASTEXITCODE -ne 0) {
    Write-Host "Docker not found. Install from: https://www.docker.com/products/docker-desktop/" -ForegroundColor Red
    exit 1
}
Write-Host "OK" -ForegroundColor Green

# Check Firebase credentials
Write-Host "[2/5] Checking Firebase credentials..." -ForegroundColor Yellow
if (-not (Test-Path ".\firebase-service-account.json")) {
    Write-Host "ERROR: firebase-service-account.json not found!" -ForegroundColor Red
    Write-Host "Download from: https://console.firebase.google.com/project/cloudarena-16ac5/settings/serviceaccounts/adminsdk" -ForegroundColor Yellow
    exit 1
}
Write-Host "OK" -ForegroundColor Green

# Check .env
Write-Host "[3/5] Checking .env..." -ForegroundColor Yellow
if (-not (Test-Path ".\.env")) {
    Copy-Item ".\.env.example" ".\.env"
    Write-Host "Created .env from example. Please edit FIREBASE_API_KEY" -ForegroundColor Yellow
    exit 1
}
Write-Host "OK" -ForegroundColor Green

# Build
Write-Host "[4/5] Building Docker images (5-10 minutes)..." -ForegroundColor Yellow
docker-compose build
if ($LASTEXITCODE -ne 0) {
    Write-Host "Build failed" -ForegroundColor Red
    exit 1
}
Write-Host "OK" -ForegroundColor Green

# Start
Write-Host "[5/5] Starting containers..." -ForegroundColor Yellow
docker-compose up -d
if ($LASTEXITCODE -ne 0) {
    Write-Host "Start failed" -ForegroundColor Red
    exit 1
}
Write-Host "OK" -ForegroundColor Green

Write-Host ""
Write-Host "Deployment Complete!" -ForegroundColor Green
Write-Host "Services: http://localhost:8901" -ForegroundColor Cyan
