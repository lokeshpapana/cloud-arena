@echo off
echo ===================================
echo CloudArena Docker Deployment
echo ===================================
echo.

echo [1/5] Checking Docker...
docker --version
if errorlevel 1 (
    echo ERROR: Docker not found
    echo Install from: https://www.docker.com/products/docker-desktop/
    pause
    exit /b 1
)
echo OK

echo [2/5] Checking Firebase credentials...
if not exist "firebase-service-account.json" (
    echo ERROR: firebase-service-account.json not found!
    echo Download from: https://console.firebase.google.com/project/cloudarena-16ac5/settings/serviceaccounts/adminsdk
    pause
    exit /b 1
)
echo OK

echo [3/5] Checking .env...
if not exist ".env" (
    copy ".env.example" ".env"
    echo Created .env - Please edit FIREBASE_API_KEY
    pause
    exit /b 1
)
echo OK

echo [4/5] Building Docker images (this may take 5-10 minutes)...
docker-compose build
if errorlevel 1 (
    echo ERROR: Build failed
    pause
    exit /b 1
)
echo OK

echo [5/5] Starting containers...
docker-compose up -d
if errorlevel 1 (
    echo ERROR: Start failed
    pause
    exit /b 1
)
echo OK

echo.
echo ===================================
echo Deployment Complete!
echo ===================================
echo.
echo Services running:
echo   Monitor API: http://localhost:8901
echo   Game Server: port 7777
echo   Compression: http://localhost:8080
echo.
echo Test: curl http://localhost:8901/health
echo.
pause
