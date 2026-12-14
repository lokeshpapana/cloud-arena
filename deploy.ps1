# CloudArena Docker Deployment Script (Windows PowerShell)
# Run as: .\deploy.ps1

Write-Host "═══════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "    CloudArena Docker Deployment" -ForegroundColor Cyan
Write-Host "═══════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""

# Check if Docker is installed
Write-Host "[1/7] Checking Docker installation..." -ForegroundColor Yellow
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    Write-Host "✗ Docker not found. Please install Docker Desktop:" -ForegroundColor Red
    Write-Host "  https://www.docker.com/products/docker-desktop/" -ForegroundColor Red
    exit 1
}
Write-Host "✓ Docker found" -ForegroundColor Green

# Check if Docker is running
Write-Host "[2/7] Checking Docker status..." -ForegroundColor Yellow
docker info > $null 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "✗ Docker is not running. Please start Docker Desktop." -ForegroundColor Red
    exit 1
}
Write-Host "✓ Docker is running" -ForegroundColor Green

# Check for firebase-service-account.json
Write-Host "[3/7] Checking Firebase credentials..." -ForegroundColor Yellow
if (-not (Test-Path ".\firebase-service-account.json")) {
    Write-Host "✗ firebase-service-account.json not found!" -ForegroundColor Red
    Write-Host "" -ForegroundColor Red
    Write-Host "REQUIRED STEPS:" -ForegroundColor Yellow
    Write-Host "1. Go to: https://console.firebase.google.com/project/cloudarena-16ac5/settings/serviceaccounts/adminsdk" -ForegroundColor White
    Write-Host "2. Click 'Generate new private key'" -ForegroundColor White
    Write-Host "3. Save as: firebase-service-account.json" -ForegroundColor White
    Write-Host "4. Place in: $PWD" -ForegroundColor White
    Write-Host ""
    Write-Host "See FIREBASE_SETUP_GUIDE.md for detailed instructions." -ForegroundColor Yellow
    exit 1
}
Write-Host "✓ Firebase credentials found" -ForegroundColor Green

# Check for .env file
Write-Host "[4/7] Checking environment configuration..." -ForegroundColor Yellow
if (-not (Test-Path ".\.env")) {
    Write-Host "✗ .env file not found (but .env.example exists)" -ForegroundColor Red
    Write-Host "  Copying .env.example to .env..." -ForegroundColor Yellow
    Copy-Item ".\.env.example" ".\.env"
    Write-Host "✓ Created .env file" -ForegroundColor Green
    Write-Host ""
    Write-Host "⚠ IMPORTANT: Edit .env and add your FIREBASE_API_KEY" -ForegroundColor Yellow
    Write-Host "  Get it from: https://console.firebase.google.com/project/cloudarena-16ac5/settings/general" -ForegroundColor White
    Write-Host ""
    Read-Host "Press Enter after updating .env file"
}
Write-Host "✓ Environment file found" -ForegroundColor Green

# Validate .env has Firebase API key
Write-Host "[5/7] Validating Firebase API key..." -ForegroundColor Yellow
$envContent = Get-Content ".\.env" -Raw
if ($envContent -match "FIREBASE_API_KEY=your_api_key_here" -or $envContent -notmatch "FIREBASE_API_KEY=\S+") {
    Write-Host "✗ FIREBASE_API_KEY not configured in .env" -ForegroundColor Red
    Write-Host "  Edit .env and replace 'your_api_key_here' with actual key" -ForegroundColor Yellow
    exit 1
}
Write-Host "✓ Firebase API key configured" -ForegroundColor Green

# Build Docker images
Write-Host "[6/7] Building Docker images (this may take 5-10 minutes)..." -ForegroundColor Yellow
Write-Host "  Building compression-api..." -ForegroundColor Cyan
docker-compose build compression-api
if ($LASTEXITCODE -ne 0) {
    Write-Host "✗ Failed to build compression-api" -ForegroundColor Red
    exit 1
}

Write-Host "  Building monitor-api..." -ForegroundColor Cyan
docker-compose build monitor-api
if ($LASTEXITCODE -ne 0) {
    Write-Host "✗ Failed to build monitor-api" -ForegroundColor Red
    exit 1
}

Write-Host "  Building game-server..." -ForegroundColor Cyan
docker-compose build game-server
if ($LASTEXITCODE -ne 0) {
    Write-Host "✗ Failed to build game-server" -ForegroundColor Red
    exit 1
}
Write-Host "✓ All images built successfully" -ForegroundColor Green

# Start containers
Write-Host "[7/7] Starting containers..." -ForegroundColor Yellow
docker-compose up -d
if ($LASTEXITCODE -ne 0) {
    Write-Host "✗ Failed to start containers" -ForegroundColor Red
    exit 1
}
Write-Host "✓ All containers started" -ForegroundColor Green

Write-Host ""
Write-Host "═══════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "    Deployment Complete!" -ForegroundColor Green
Write-Host "═══════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""
Write-Host "Services running:" -ForegroundColor Yellow
Write-Host "  • Game Server:      http://localhost:7777" -ForegroundColor White
Write-Host "  • Monitor API:      http://localhost:8901" -ForegroundColor White
Write-Host "  • Compression API:  http://localhost:8080" -ForegroundColor White
Write-Host ""
Write-Host "Check status:" -ForegroundColor Yellow
Write-Host "  docker-compose ps" -ForegroundColor White
Write-Host ""
Write-Host "View logs:" -ForegroundColor Yellow
Write-Host "  docker-compose logs -f monitor-api" -ForegroundColor White
Write-Host ""
Write-Host "Test health:" -ForegroundColor Yellow
Write-Host "  curl http://localhost:8901/health" -ForegroundColor White
Write-Host ""
Write-Host "Stop services:" -ForegroundColor Yellow
Write-Host "  docker-compose down" -ForegroundColor White
Write-Host ""
Write-Host "═══════════════════════════════════════════════════════════" -ForegroundColor Cyan
