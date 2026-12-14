#!/usr/bin/env pwsh
# Launch Godot client, let it run, monitor logs

Write-Host "Starting Godot client..."
Write-Host "Command: Godot_v4.7-stable_win64.exe\Godot_v4.7-stable_win64.exe --path godot --local"
Write-Host ""
Write-Host "In the game:"
Write-Host "1. Click PLAY"
Write-Host "2. Enter player name"
Write-Host "3. Select avatar"
Write-Host "4. Click CREATE ROOM"
Write-Host ""
Write-Host "Watch for logs below showing:"
Write-Host "  - [RoomRegistry] Body size: (should be > 0)"
Write-Host "  - [RoomRegistry] Body (text): (should show JSON)"
Write-Host "  - [RoomRegistry] ✓ Room XXXXXX registered successfully"
Write-Host ""

& "Godot_v4.7-stable_win64.exe\Godot_v4.7-stable_win64.exe" --path godot --local
