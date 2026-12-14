# CloudArena Deployment Testing Script
# Run after successful deployment: .\test_deployment.ps1

Write-Host "═══════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "    CloudArena Deployment Tests" -ForegroundColor Cyan
Write-Host "═══════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""

$baseUrl = "http://localhost:8901"
$testsPassed = 0
$testsFailed = 0

# Helper function to test endpoints
function Test-Endpoint {
    param(
        [string]$Name,
        [string]$Url,
        [string]$Method = "GET",
        [hashtable]$Body = @{}
    )
    
    Write-Host "Testing: $Name..." -ForegroundColor Yellow -NoNewline
    
    try {
        if ($Method -eq "GET") {
            $response = Invoke-WebRequest -Uri $Url -Method GET -UseBasicParsing -TimeoutSec 10
        } else {
            $jsonBody = $Body | ConvertTo-Json
            $response = Invoke-WebRequest -Uri $Url -Method $Method -Body $jsonBody -ContentType "application/json" -UseBasicParsing -TimeoutSec 10
        }
        
        if ($response.StatusCode -eq 200) {
            Write-Host " ✓ PASS" -ForegroundColor Green
            return $true
        } else {
            Write-Host " ✗ FAIL (Status: $($response.StatusCode))" -ForegroundColor Red
            return $false
        }
    } catch {
        Write-Host " ✗ FAIL ($($_.Exception.Message))" -ForegroundColor Red
        return $false
    }
}

# Test 1: Health Check
Write-Host "[1/8] Health Checks" -ForegroundColor Cyan
if (Test-Endpoint "Monitor API Health" "$baseUrl/health") { $testsPassed++ } else { $testsFailed++ }
if (Test-Endpoint "Compression API Health" "http://localhost:8080/health") { $testsPassed++ } else { $testsFailed++ }

# Test 2: Docker Status
Write-Host ""
Write-Host "[2/8] Docker Container Status" -ForegroundColor Cyan
$containers = docker-compose ps --format json | ConvertFrom-Json
foreach ($container in $containers) {
    $status = $container.State
    if ($status -eq "running") {
        Write-Host "  ✓ $($container.Service) is running" -ForegroundColor Green
        $testsPassed++
    } else {
        Write-Host "  ✗ $($container.Service) is $status" -ForegroundColor Red
        $testsFailed++
    }
}

# Test 3: Game Server Port Check
Write-Host ""
Write-Host "[3/8] Network Port Checks" -ForegroundColor Cyan
$ports = @(7777, 8901, 8080)
foreach ($port in $ports) {
    $connection = Test-NetConnection -ComputerName localhost -Port $port -WarningAction SilentlyContinue
    if ($connection.TcpTestSucceeded) {
        Write-Host "  ✓ Port $port is open" -ForegroundColor Green
        $testsPassed++
    } else {
        Write-Host "  ✗ Port $port is closed" -ForegroundColor Red
        $testsFailed++
    }
}

# Test 4: Firebase Connection
Write-Host ""
Write-Host "[4/8] Firebase Integration" -ForegroundColor Cyan
Write-Host "  Checking Firebase connectivity..." -ForegroundColor Yellow -NoNewline
try {
    $response = Invoke-WebRequest -Uri "$baseUrl/health" -UseBasicParsing
    $healthData = $response.Content | ConvertFrom-Json
    if ($healthData.firebase -eq "connected") {
        Write-Host " ✓ PASS" -ForegroundColor Green
        $testsPassed++
    } else {
        Write-Host " ✗ FAIL (Firebase not connected)" -ForegroundColor Red
        $testsFailed++
    }
} catch {
    Write-Host " ✗ FAIL" -ForegroundColor Red
    $testsFailed++
}

# Test 5: Create Room (Server Health Check)
Write-Host ""
Write-Host "[5/8] Room Creation with Health Check" -ForegroundColor Cyan
$createRoomBody = @{
    host_uid = "test_user_$(Get-Random)"
    display_name = "TestPlayer"
}
if (Test-Endpoint "Create Room" "$baseUrl/api/rooms/create" "POST" $createRoomBody) {
    $testsPassed++
    
    # Extract room_id from response for further tests
    try {
        $roomResponse = Invoke-WebRequest -Uri "$baseUrl/api/rooms/create" -Method POST -Body ($createRoomBody | ConvertTo-Json) -ContentType "application/json" -UseBasicParsing
        $roomData = $roomResponse.Content | ConvertFrom-Json
        $script:testRoomId = $roomData.room_id
        Write-Host "  Room ID: $script:testRoomId" -ForegroundColor Cyan
    } catch {
        Write-Host "  Could not extract room ID" -ForegroundColor Yellow
    }
} else {
    $testsFailed++
}

# Test 6: Join Room
if ($script:testRoomId) {
    Write-Host ""
    Write-Host "[6/8] Room Join" -ForegroundColor Cyan
    $joinRoomBody = @{
        player_uid = "test_player2_$(Get-Random)"
        display_name = "Player2"
    }
    if (Test-Endpoint "Join Room" "$baseUrl/api/rooms/$script:testRoomId/join" "POST" $joinRoomBody) {
        $testsPassed++
    } else {
        $testsFailed++
    }
} else {
    Write-Host ""
    Write-Host "[6/8] Room Join - SKIPPED (no room created)" -ForegroundColor Yellow
}

# Test 7: Database Check
Write-Host ""
Write-Host "[7/8] Database Connectivity" -ForegroundColor Cyan
Write-Host "  Checking SQLite database..." -ForegroundColor Yellow -NoNewline
if (Test-Path ".\monitor_data\cloud_arena_monitor.db") {
    Write-Host " ✓ PASS" -ForegroundColor Green
    $testsPassed++
} else {
    Write-Host " ✗ FAIL (Database not created)" -ForegroundColor Red
    $testsFailed++
}

# Test 8: Logs Check
Write-Host ""
Write-Host "[8/8] Log Files" -ForegroundColor Cyan
$logDirs = @("game_logs", "monitor_data", "compression_results")
foreach ($dir in $logDirs) {
    if (Test-Path ".\$dir") {
        Write-Host "  ✓ $dir directory exists" -ForegroundColor Green
        $testsPassed++
    } else {
        Write-Host "  ✗ $dir directory missing" -ForegroundColor Red
        $testsFailed++
    }
}

# Summary
Write-Host ""
Write-Host "═══════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "    Test Results" -ForegroundColor Cyan
Write-Host "═══════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""
Write-Host "  Passed: $testsPassed" -ForegroundColor Green
Write-Host "  Failed: $testsFailed" -ForegroundColor Red
Write-Host ""

if ($testsFailed -eq 0) {
    Write-Host "✓ All tests passed! CloudArena is ready to use." -ForegroundColor Green
    Write-Host ""
    Write-Host "Next steps:" -ForegroundColor Yellow
    Write-Host "  1. Configure mobile app (see FIREBASE_SETUP_GUIDE.md)" -ForegroundColor White
    Write-Host "  2. Test with real players" -ForegroundColor White
    Write-Host "  3. Deploy to cloud (Oracle/DigitalOcean)" -ForegroundColor White
} else {
    Write-Host "⚠ Some tests failed. Check logs:" -ForegroundColor Yellow
    Write-Host "  docker-compose logs -f" -ForegroundColor White
}

Write-Host ""
Write-Host "═══════════════════════════════════════════════════════════" -ForegroundColor Cyan
