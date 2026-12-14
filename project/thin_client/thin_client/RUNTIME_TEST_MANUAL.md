# Cloud Arena - Two-Client Multiplayer Runtime Test (Manual)

**Date:** October 29, 2026  
**Type:** Manual User-Executed Test  
**Objective:** Verify two real Godot game clients can connect, play together, and synchronize multiplayer state

---

## Prerequisites

Before running the test:

1. **Verify project structure:**
   - `godot/` folder with project.godot
   - `Godot_v4.7-stable_win64.exe/Godot_v4.7-stable_win64.exe` executable exists
   - `proxy_server.py` file in project root
   - `godot/scripts/game/GameRoot.gd` and all networking scripts present

2. **Close any existing Godot instances**
   - `taskkill /IM Godot_v4.7-stable_win64.exe /F`

---

## Test Setup (5 minutes)

### Step 1: Open Terminal #1 - Proxy Server

```powershell
cd C:\Users\rdeek\Desktop\sem5\cloud\project\thin_client\thin_client
python proxy_server.py
```

**Expected output:**
```
[PROXY] Cloud Arena Proxy Server
[PROXY] Port: 10000
[PROXY] Registry: /registry/*
[PROXY] Game WebSocket: / (proxied to :10001)
[PROXY] Ready!
```

**Wait 2 seconds, then proceed to Step 2.**

### Step 2: Open Terminal #2 - Godot Dedicated Server

```powershell
cd C:\Users\rdeek\Desktop\sem5\cloud\project\thin_client\thin_client
& ".\Godot_v4.7-stable_win64.exe\Godot_v4.7-stable_win64.exe" --headless --path godot
```

**Expected output:**
```
[GameRoot] ========================================
[GameRoot] CLOUD ARENA - DEDICATED SERVER MODE
[GameRoot] ========================================
```

**Wait 5 seconds for server to initialize, then proceed to Step 3.**

---

## Test Execution (10 minutes)

### Step 3: Launch Client #1 - Room Creator

Open **Terminal #3** and run:

```powershell
cd C:\Users\rdeek\Desktop\sem5\cloud\project\thin_client\thin_client
& ".\Godot_v4.7-stable_win64.exe\Godot_v4.7-stable_win64.exe" --path godot
```

**Wait for Godot to launch (~10 seconds).**

**Client #1 UI Steps:**
1. Main menu appears
2. Click "CREATE ROOM"
3. Enter player name (e.g., "Player1")
4. Click avatar to select (any avatar)
5. Click "CREATE ROOM" button
6. **RECORD THE 6-DIGIT CODE** that appears on screen (e.g., "123456")

**Expected state:**
- Room created message shows
- 6-digit code displayed
- Status shows "LOBBY" state
- Waiting for players

---

### Step 4: Launch Client #2 - Room Joiner

Open **Terminal #4** and run:

```powershell
cd C:\Users\rdeek\Desktop\sem5\cloud\project\thin_client\thin_client
& ".\Godot_v4.7-stable_win64.exe\Godot_v4.7-stable_win64.exe" --path godot
```

**Wait for Godot to launch (~10 seconds).**

**Client #2 UI Steps:**
1. Main menu appears
2. Click "JOIN ROOM"
3. Enter player name (e.g., "Player2")
4. Click avatar to select (any avatar, different from Player1)
5. Enter the 6-digit code from Client #1
6. Click "JOIN ROOM" button

**Expected state:**
- Both clients should show "2/8 players"
- Both should show player names and avatars
- Both should be in "LOBBY" state

---

## Test 1: Room Creation and Joining

**Expected Results:**
- ✓ Client 1 receives 6-digit room code
- ✓ Client 2 successfully joins using that code
- ✓ Proxy routes both clients correctly
- ✓ Server accepts both players
- ✓ Both clients show 2 players in lobby

**Pass/Fail:** _______________

**Observations:**
- Code format: (should be 6 digits)
- Join latency: (record time)
- Error messages: (if any)

---

## Test 2: Both Players in Same Match

**On both clients:**
1. Click "START MATCH" button (should be available when at least 2 players)
2. Wait for match to load (~3 seconds)

**Expected Results:**
- ✓ Both clients enter match scene
- ✓ Match timer starts counting down
- ✓ Both players spawn on map
- ✓ Both can see each other's character models
- ✓ Both can see each other's player names above head

**Pass/Fail:** _______________

**Observations:**
- Load time: (seconds)
- Both visible: Yes/No
- Names visible: Yes/No
- Match timer synchronized: Yes/No

---

## Test 3: Player Synchronization - Movement

**Client 1:**
1. Use WASD to move your character
2. Observe Client 2's view: does Client 1's character move?

**Client 2:**
1. Use WASD to move your character
2. Observe Client 1's view: does Client 2's character move?

**Expected Results:**
- ✓ Movement updates arrive in <200ms
- ✓ Position smoothly interpolates
- ✓ Both clients show same player positions
- ✓ No "teleporting" or jittering

**Pass/Fail:** _______________

**Observations:**
- Movement sync: (smooth/jerky/delayed)
- Max observed latency: (ms)
- Desync distance: (meters, should be <1m)

---

## Test 4: Player Synchronization - Rotation/Aiming

**Client 1:**
1. Move mouse to rotate your view
2. Observe Client 2: does your head rotate?

**Client 2:**
1. Move mouse to rotate your view
2. Observe Client 1: does your head rotate?

**Expected Results:**
- ✓ Rotation updates sync in <200ms
- ✓ Smooth head/body rotation on other client
- ✓ Aiming reticle follows player rotation
- ✓ No visible rotation delays (< 100ms)

**Pass/Fail:** _______________

**Observations:**
- Rotation sync: (smooth/laggy)
- Max observed latency: (ms)
- Visible discrepancies: (describe)

---

## Test 5: Shooting and Damage

**Client 1:**
1. Press SPACE (or mouse click) to shoot
2. Aim at Client 2's character
3. Fire ~10 shots
4. Observe Client 2's health bar

**Client 2:**
1. Watch your health bar decrease
2. Observe hits on your character
3. Watch killfeed (top-right corner)

**Expected Results:**
- ✓ Shots visible on both clients
- ✓ Impact effects show up (particles, etc.)
- ✓ Damage received (health decreases on Client 2)
- ✓ Killfeed updates on both clients
- ✓ Server calculates hits (not client-authoritative)

**Pass/Fail:** _______________

**Observations:**
- Shots registered: (Y/N)
- Damage numbers match: (Y/N)
- Killfeed updates: (Y/N)
- Hit registration lag: (ms)

---

## Test 6: Death and Respawn

**Client 1:**
1. Continue shooting Client 2 until health reaches 0

**Client 2:**
1. Watch health bar reach 0
2. Observe: does character ragdoll or disappear?
3. Wait for respawn (should be 3-5 seconds)
4. Observe: do you respawn at a spawn point?

**Both Clients:**
1. Check killfeed: does it show "Player1 killed Player2"?
2. Check scores: does Client 1's kill count increase?

**Expected Results:**
- ✓ Death detected on both clients simultaneously
- ✓ Ragdoll/death animation plays
- ✓ Player respawns after 3-5 seconds
- ✓ Killfeed shows correct killer and victim
- ✓ Scores update on both clients
- ✓ Respawned player is invulnerable briefly

**Pass/Fail:** _______________

**Observations:**
- Death sync latency: (ms)
- Respawn location: (correct/incorrect)
- Killfeed accuracy: (Y/N)
- Score update delay: (ms)

---

## Test 7: Score and Match Stats

**After at least 2-3 kills:**

**Both Clients:**
1. Observe scoreboard (TAB key or top-right HUD)
2. Check: Does it show both players?
3. Check: Do kill counts match?
4. Check: Are deaths counted correctly?

**Expected Results:**
- ✓ Scoreboard visible and accurate
- ✓ Both players listed with correct names
- ✓ Kill counts match across both clients
- ✓ Death counts match across both clients
- ✓ Team scores (if applicable) match
- ✓ Updates in <1 second when kills happen

**Pass/Fail:** _______________

**Observations:**
- Scoreboard accuracy: (matches/differs)
- Update delay: (ms)
- Any missing stats: (describe)

---

## Test 8: Server and Client Logs

**After match (or if issues occurred):**

### Check Proxy Server Output (Terminal #1)
Look for:
- WebSocket connections established
- Room registration/lookup requests
- Message routing activity
- Any errors or disconnections

**Expected Log Lines:**
```
[ws] New client connection from 127.0.0.1
[proxy] Route hello from client
[registry] Room lookup code=123456
[proxy] Route snapshot with 2 players
```

### Check Godot Server Console (Terminal #2)
Look for:
- Player join confirmations
- Snapshot broadcast frequency
- No unhandled exceptions
- Network state transitions

**Expected Log Lines:**
```
[GameRoot] Player joined: Player1 (cid=1)
[GameRoot] Player joined: Player2 (cid=2)
[GameRoot] Broadcasting snapshots: 2 players
```

### Check Godot Client #1 Console
Look for:
- Room creation success
- Connection to server
- Snapshot reception
- No network errors

### Check Godot Client #2 Console
Look for:
- Room lookup success
- Connection to server
- Welcome acceptance
- Snapshot reception

**Expected Results:**
- ✓ All logs show successful connections
- ✓ No "connection refused" errors
- ✓ No timeout errors
- ✓ All snapshots processed without error
- ✓ Smooth logging (not too spammy)

**Pass/Fail:** _______________

**Log Issues Found:**
(describe any errors)

---

## Final Results Summary

| Test | Pass/Fail | Notes |
|------|-----------|-------|
| 1. Room Creation & Joining | | |
| 2. Both in Match | | |
| 3. Movement Sync | | |
| 4. Rotation Sync | | |
| 5. Shooting & Damage | | |
| 6. Death & Respawn | | |
| 7. Scores & Stats | | |
| 8. Logs (No Errors) | | |

---

## Overall Result

**MULTIPLAYER TEST RESULT:** _______________
(PASS / FAIL)

**If FAIL, describe issues:**

---

## Troubleshooting

If any test fails, try:

1. **Clients can't connect:**
   - Verify proxy is running (`python proxy_server.py`)
   - Verify server is running (check Terminal #2)
   - Check firewall isn't blocking ports 10000-10001
   - Try restarting all processes

2. **Players don't see each other:**
   - Check snapshots are broadcasting (server console)
   - Verify network messages in logs
   - Try moving to trigger position sync

3. **Lag/Desync:**
   - Check network latency (ping 127.0.0.1)
   - Reduce graphics quality if CPU-bound
   - Verify no other processes using network

4. **Crashes:**
   - Check client console for exceptions
   - Verify all required godot/scripts files exist
   - Rebuild project if scripts changed

---

## How to Run Test Automatically (Future)

After manual verification, use:

```powershell
python automated_multiplayer_test.py
```

This will script the entire test sequence and generate a report.

---

**Test Date:** _____________  
**Tester Name:** _____________  
**System:** Windows, Godot 4.7  
**Result:** PASS / FAIL  

