# Multiplayer Testing Protocol - 2 Human Players

**Objective**: Verify that two human clients can connect, see each other, and play a full match without bots.

**Duration**: ~15 minutes per test

---

## Test Setup

### Prerequisites
- Two separate Windows PCs or VMs with network connectivity
- Godot 4.7 installed or Godot executable available
- Cloud Arena project cloned on both machines

### Network Configuration
- **Same LAN**: 192.168.x.x network or similar
- **OR**: One machine runs server, other connects via IP address

---

## Test Scenario 1: Local LAN (Both Clients on Same Machine)

**Goal**: Verify networking works with 2 Godot instances on same machine

### Steps

1. **Start Godot Client 1**
   ```
   cd \path\to\cloud_arena
   godot --path .
   ```
   - Wait for splash screen
   - Click "Play"
   - Game loads main menu

2. **Start Godot Client 2** (in new terminal)
   ```
   cd \path\to\cloud_arena
   godot --path . --main-pack cloud_arena_2.pck  # optional: use different port
   ```
   - Both instances should load

3. **Create Room (Client 1)**
   - Click "Create Room"
   - Wait for 6-digit code (e.g., "123456")
   - **SCREENSHOT**: Room code should display
   - Verify: **NO BOTS** in player list

4. **Join Room (Client 2)**
   - Click "Join Room"
   - Enter code from Client 1 ("123456")
   - **Wait**: 2-3 seconds for connection
   - **SCREENSHOT**: Client 2 shows Client 1 in lobby

5. **Verify Lobby (Both)**
   - Client 1 lobby shows: "Player 1 (You)" [team 0]
   - Client 2 lobby shows: "Player 2" [team 1]
   - **NO BOTS** in either player list
   - Both players ready status visible

6. **Start Match (Client 1)**
   - Client 1 host clicks "Start Match" button
   - Both clients show countdown "3... 2... 1..."
   - Both transition to PLAYING phase

7. **Test Movement (Both)**
   - Client 1 presses W (move forward)
   - Client 2 should see Client 1 moving in real-time
   - Switch: Client 2 moves, Client 1 observes
   - **PASS**: Both see each other moving

8. **Test Shooting (Both)**
   - Client 1 aims at Client 2
   - Client 1 presses fire (left mouse click)
   - Client 1 sees: tracer line, impact effect
   - Client 2 sees: tracer coming toward them
   - Client 2 health bar drops
   - **PASS**: Damage synchronized

9. **Test Respawning**
   - Continue shooting until Client 2 dies
   - Client 2 sees death screen
   - Client 1 sees "+1 KILL" notification
   - After 3 seconds: Client 2 respawns at different location
   - **PASS**: Respawn synchronized

10. **Complete Match**
    - Play until time runs out or one team wins
    - Both see results screen
    - Scores match between clients
    - **PASS**: Match completed successfully

### Expected Results

```
✓ No bots appear in lobby
✓ Movement synchronized
✓ Shooting synchronized  
✓ Damage/health synchronized
✓ Death/respawn synchronized
✓ Scores accurate
✓ No disconnects
✓ Match completes normally
```

---

## Test Scenario 2: Separate Networks (Dedicated Server)

**Goal**: Verify networking works over internet/separate networks

### Setup

**Server Machine**:
```bash
cd /path/to/cloud_arena
godot --headless --path . &  # Runs as dedicated server
```

**Client 1 Machine**:
- Get server machine IP (e.g., 192.168.1.100)
- Configure ServerConfig to use that IP
- Start Godot
- Create room
- Note 6-digit code

**Client 2 Machine**:
- Same IP configuration
- Start Godot
- Join using code from Client 1

### Expected Results
- Same as Scenario 1, plus:
- Latency visible but acceptable (<100ms)
- No firewall/NAT issues
- Consistent connection throughout match

---

## Test Scenario 3: Cross-Platform (PC + Android)

**Goal**: Verify Windows PC and Android client can play together

### Prerequisites
- Windows PC with Godot
- Android device with Godot app or APK built from project
- Both on same WiFi network

### Steps
1. PC creates room, gets code
2. Android joins using same code
3. Verify: Both see each other in lobby
4. Start match
5. PC player shoots Android player
6. Android player shoots back
7. Match completes

### Expected Results
- Same as Scenario 1
- Touch controls work on Android
- No platform-specific issues
- Same match state on both devices

---

## Failure Modes & Recovery

### "Cannot connect"
- Verify firewall allows port 10001
- Verify both machines can ping each other
- Check ServerConfig.gd for correct IP
- Test: `telnet server_ip 10001`

### "Room not found"
- Verify room code is correct (6 digits)
- Verify host machine still has room created
- Check: Room hasn't expired (10 minute timeout)

### "Players not synchronized"
- Check latency (should be <100ms)
- Verify no packet loss
- Look for error messages in console
- May indicate network transport issue

### "Bots appear"
- **FAILURE**: Bot removal incomplete
- Check GameRoot.gd for any remaining bot code
- Verify no bots added programmatically

---

## Success Criteria

**Test passes if ALL of the following are true**:

1. ✓ No bots appear in lobby
2. ✓ Both players can move and see movement
3. ✓ Shooting works (tracer visible, impact visible)
4. ✓ Damage/health synchronized
5. ✓ Death/respawn works correctly
6. ✓ Scores update for both clients
7. ✓ Match can run full duration without disconnects
8. ✓ Results screen shows same data on both clients
9. ✓ Players can play multiple matches back-to-back
10. ✓ All clients exit gracefully

---

## Test Results Log

### Test 1: Local LAN - [DATE]
- Result: [ ] PASS [ ] FAIL
- Notes: ___________________________

### Test 2: Separate Networks - [DATE]
- Result: [ ] PASS [ ] FAIL
- Latency: _____ ms
- Notes: ___________________________

### Test 3: Cross-Platform - [DATE]
- Result: [ ] PASS [ ] FAIL
- Devices: PC + Android
- Notes: ___________________________

---

## Debugging Checklist

Before declaring failure, verify:

- [ ] Godot compiles without errors
- [ ] Project loads without crashes
- [ ] Network transport initialized
- [ ] Room manager working
- [ ] Registry responding
- [ ] Firewall not blocking ports
- [ ] Enough players connected
- [ ] Match not in GAMEOVER state

---

## Next Steps After Testing

If all tests pass:
1. Deploy to Render.com (cloud server)
2. Test with geographic separation
3. Stress test: 4v4 match
4. Performance profiling
5. Build Android APK for distribution

If tests fail:
1. Check console logs for errors
2. Identify specific failure point
3. Fix root cause
4. Retest that scenario
5. Continue to next scenario only after pass

---

## Notes

- **Bot verification**: Press Tab during match - scoreboard should show ONLY human player names, no bot names
- **Performance**: Monitor CPU/RAM - should stay under 60%
- **Latency**: Try jittering (packet delay simulator) for 50-100ms latency
- **Stability**: Run each test at least 2x to confirm consistent behavior

