#!/usr/bin/env pwsh
<#
.SYNOPSIS
Cloud Arena - Two-Client Multiplayer Runtime Test Launcher
.DESCRIPTION
Launches proxy and Godot server, then guides user through two-client test sequence
.EXAMPLE
.\RUN_MULTIPLAYER_TEST.ps1
#>

$ErrorActionPreference = "Continue"

function Write-Title {
    param([string]$Text)
    Write-Host ""
    Write-Host ("=" * 70) -ForegroundColor Cyan
    Write-Host $Text -ForegroundColor Cyan
    Write-Host ("=" * 70) -ForegroundColor Cyan
    Write-Host ""
}

function Write-Step {
    param([string]$Text, [int]$Number)
    Write-Host "[STEP $Number] $Text" -ForegroundColor Green
}

function Write-Info {
    param([string]$Text)
    Write-Host "[INFO] $Text" -ForegroundColor Yellow
}

function Write-Error-Custom {
    param([string]$Text)
    Write-Host "[ERROR] $Text" -ForegroundColor Red
}

function Confirm-Continue {
    param([string]$Message)
    $response = Read-Host "$Message (y/n)"
    return $response -eq "y" -or $response -eq "yes"
}

Write-Title "CLOUD ARENA - TWO-CLIENT MULTIPLAYER TEST"

Write-Info "This script will guide you through testing multiplayer gameplay with two real Godot clients."
Write-Info ""
Write-Info "Requirements:"
Write-Info "  - Two terminal windows (or use 'Start-Process' to open them automatically)"
Write-Info "  - Godot executable present in: Godot_v4.7-stable_win64.exe\"
Write-Info "  - Project files in: godot\"
Write-Info ""

if (-not (Confirm-Continue "Ready to start?")) {
    Write-Host "Test cancelled."
    exit 1
}

Write-Title "STEP 1: TERMINAL #1 - PROXY SERVER"
Write-Step "Opening new terminal for proxy server..." 1

try {
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot'; python proxy_server.py"
    Write-Info "Proxy server started"
}
catch {
    Write-Error-Custom "Failed to start proxy server: $_"
    exit 1
}

Write-Info "Waiting 3 seconds for proxy to initialize..."
Start-Sleep -Seconds 3

Write-Title "STEP 2: TERMINAL #2 - GODOT SERVER"
Write-Step "Opening new terminal for Godot dedicated server..." 2

try {
    $server_path = Join-Path $PSScriptRoot "Godot_v4.7-stable_win64.exe\Godot_v4.7-stable_win64.exe"
    
    if (-not (Test-Path $server_path)) {
        Write-Error-Custom "Godot executable not found at: $server_path"
        exit 1
    }
    
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot'; & '$server_path' --headless --path godot"
    Write-Info "Godot server started (headless mode)"
}
catch {
    Write-Error-Custom "Failed to start Godot server: $_"
    exit 1
}

Write-Info "Waiting 5 seconds for server to initialize..."
Start-Sleep -Seconds 5

Write-Title "STEP 3: TERMINAL #3 - GODOT CLIENT #1 (ROOM CREATOR)"
Write-Step "Opening new terminal for Godot client #1..." 3
Write-Info "This client will CREATE a room and get a 6-digit code"

try {
    $client_path = Join-Path $PSScriptRoot "Godot_v4.7-stable_win64.exe\Godot_v4.7-stable_win64.exe"
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot'; & '$client_path' --path godot"
    Write-Info "Godot client #1 launched"
}
catch {
    Write-Error-Custom "Failed to start Godot client #1: $_"
    exit 1
}

Write-Info "Waiting 10 seconds for Godot to fully load..."
Start-Sleep -Seconds 10

Write-Host ""
Write-Host "CLIENT #1 UI STEPS:" -ForegroundColor Cyan
Write-Host "  1. Main menu should appear"
Write-Host "  2. Click 'CREATE ROOM' button"
Write-Host "  3. Enter player name (e.g., 'Player1')"
Write-Host "  4. Click avatar to select one"
Write-Host "  5. Click 'CREATE ROOM' button again"
Write-Host "  6. RECORD THE 6-DIGIT CODE THAT APPEARS"
Write-Host ""

$code = Read-Host "Enter the 6-digit room code (or press Enter to skip)"

if ($code) {
    Write-Host "[CODE] Recorded: $code" -ForegroundColor Green
}
else {
    $code = "UNKNOWN"
    Write-Host "[CODE] Not recorded - will reference as 'your room code'" -ForegroundColor Yellow
}

Write-Title "STEP 4: TERMINAL #4 - GODOT CLIENT #2 (ROOM JOINER)"
Write-Step "Opening new terminal for Godot client #2..." 4
Write-Info "This client will JOIN the room using the 6-digit code"

try {
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot'; & '$client_path' --path godot"
    Write-Info "Godot client #2 launched"
}
catch {
    Write-Error-Custom "Failed to start Godot client #2: $_"
    exit 1
}

Write-Info "Waiting 10 seconds for Godot to fully load..."
Start-Sleep -Seconds 10

Write-Host ""
Write-Host "CLIENT #2 UI STEPS:" -ForegroundColor Cyan
Write-Host "  1. Main menu should appear"
Write-Host "  2. Click 'JOIN ROOM' button"
Write-Host "  3. Enter player name (e.g., 'Player2')"
Write-Host "  4. Click avatar to select one (different from Player1)"
Write-Host "  5. Enter the 6-digit code: $code"
Write-Host "  6. Click 'JOIN ROOM' button"
Write-Host "  7. Wait 2-3 seconds for connection"
Write-Host ""

$continue = Confirm-Continue "Did Client #2 successfully join the room?"

if (-not $continue) {
    Write-Host ""
    Write-Error-Custom "Client #2 failed to join. Troubleshooting:"
    Write-Host "  - Check proxy server output (Terminal #1) for errors"
    Write-Host "  - Verify room code entered correctly"
    Write-Host "  - Check Godot server output (Terminal #2)"
    Write-Host "  - If needed, restart all terminals and try again"
    Read-Host "Press Enter to close this window"
    exit 1
}

Write-Title "STEP 5: TEST SEQUENCE"
Write-Info "Both clients should now show 2 players in the lobby"
Write-Info "Now we'll run through the test cases..."

Write-Host ""
Write-Step "Test 1: Room Creation & Joining" "1"
Write-Host "  - Both clients visible: YES / NO"
Write-Host "  - Room code is 6 digits: YES / NO"
$result1 = Confirm-Continue "  - Both tests pass?"

Write-Host ""
Write-Step "Test 2: Start Match" "2"
Write-Host "  - Click 'START MATCH' on both clients"
Write-Host "  - Wait for load..."
Write-Host "  - Waiting 5 seconds for match to load..." -ForegroundColor Yellow
Start-Sleep -Seconds 5
Write-Host "  - Both players visible: YES / NO"
Write-Host "  - Match timer synchronized: YES / NO"
$result2 = Confirm-Continue "  - Both tests pass?"

Write-Host ""
Write-Step "Test 3: Movement Synchronization" "3"
Write-Host "  - Client 1: Use WASD to move"
Write-Host "  - Observe Client 2 screen: Does Client 1 move?"
Write-Host "  - Observe movement smoothness"
Start-Sleep -Seconds 3
$result3 = Confirm-Continue "  - Movement syncs smoothly?"

Write-Host ""
Write-Step "Test 4: Rotation Synchronization" "4"
Write-Host "  - Client 1: Move mouse to rotate view"
Write-Host "  - Observe Client 2 screen: Does Client 1's head rotate?"
Start-Sleep -Seconds 2
$result4 = Confirm-Continue "  - Rotation syncs smoothly?"

Write-Host ""
Write-Step "Test 5: Shooting & Damage" "5"
Write-Host "  - Client 1: Aim at Client 2 and press SPACE to shoot"
Write-Host "  - Fire approximately 10 shots"
Write-Host "  - Observe Client 2's health bar decreasing"
Start-Sleep -Seconds 5
$result5 = Confirm-Continue "  - Damage received by Client 2?"

Write-Host ""
Write-Step "Test 6: Death & Respawn" "6"
Write-Host "  - Client 1: Continue shooting until Client 2 dies"
Write-Host "  - Observe death animation"
Write-Host "  - Wait for respawn (3-5 seconds)"
Start-Sleep -Seconds 8
$result6 = Confirm-Continue "  - Client 2 respawned?"

Write-Host ""
Write-Step "Test 7: Scores & Statistics" "7"
Write-Host "  - Press TAB on both clients to view scoreboard"
Write-Host "  - Verify kill counts match"
$result7 = Confirm-Continue "  - Scores synchronized?"

Write-Host ""
Write-Step "Test 8: Check Logs" "8"
Write-Host "  - Observe Terminal #1 (Proxy) output"
Write-Host "  - Observe Terminal #2 (Server) output"
Write-Host "  - Look for errors or connection issues"
$result8 = Confirm-Continue "  - No errors in logs?"

Write-Title "TEST RESULTS SUMMARY"

$results = @($result1, $result2, $result3, $result4, $result5, $result6, $result7, $result8)
$passed = ($results | Where-Object { $_ } | Measure-Object).Count
$total = $results.Count

Write-Host ""
Write-Host "Test Results:" -ForegroundColor Cyan
Write-Host "  Test 1 (Room Creation): $(if($result1) { 'PASS' } else { 'FAIL' })" -ForegroundColor $(if($result1) { 'Green' } else { 'Red' })
Write-Host "  Test 2 (Match Start): $(if($result2) { 'PASS' } else { 'FAIL' })" -ForegroundColor $(if($result2) { 'Green' } else { 'Red' })
Write-Host "  Test 3 (Movement): $(if($result3) { 'PASS' } else { 'FAIL' })" -ForegroundColor $(if($result3) { 'Green' } else { 'Red' })
Write-Host "  Test 4 (Rotation): $(if($result4) { 'PASS' } else { 'FAIL' })" -ForegroundColor $(if($result4) { 'Green' } else { 'Red' })
Write-Host "  Test 5 (Shooting): $(if($result5) { 'PASS' } else { 'FAIL' })" -ForegroundColor $(if($result5) { 'Green' } else { 'Red' })
Write-Host "  Test 6 (Respawn): $(if($result6) { 'PASS' } else { 'FAIL' })" -ForegroundColor $(if($result6) { 'Green' } else { 'Red' })
Write-Host "  Test 7 (Scores): $(if($result7) { 'PASS' } else { 'FAIL' })" -ForegroundColor $(if($result7) { 'Green' } else { 'Red' })
Write-Host "  Test 8 (Logs): $(if($result8) { 'PASS' } else { 'FAIL' })" -ForegroundColor $(if($result8) { 'Green' } else { 'Red' })

Write-Host ""
Write-Host "TOTAL: $passed / $total TESTS PASSED" -ForegroundColor $(if($passed -eq $total) { 'Green' } else { 'Yellow' })

if ($passed -eq $total) {
    Write-Host ""
    Write-Host "SUCCESS - ALL TESTS PASSED - MULTIPLAYER IS WORKING" -ForegroundColor Green
    Write-Host ""
    Write-Host "Next steps:"
    Write-Host "  1. Deploy proxy_server.py to Render.com"
    Write-Host "  2. Update ServerConfig.gd with Render URL"
    Write-Host "  3. Build Android APK targeting public server"
    Write-Host "  4. Deploy to Android devices"
    Write-Host "  5. Test on real phones over internet"
}
else {
    Write-Host ""
    Write-Host "WARNING: $($total - $passed) tests failed" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Troubleshooting:"
    Write-Host "  - Check Terminal #1 (proxy) for errors"
    Write-Host "  - Check Terminal #2 (server) for errors"
    Write-Host "  - Verify network connectivity"
    Write-Host "  - Try restarting all terminals"
    Write-Host "  - Contact support with error messages"
}

Write-Host ""
Read-Host "Press Enter to close this window"
