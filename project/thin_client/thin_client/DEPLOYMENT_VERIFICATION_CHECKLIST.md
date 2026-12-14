# Cloud Arena - Deployment Verification Checklist

**Verification Date:** October 29, 2026  
**Status:** ⚠️ 5 CRITICAL ISSUES IDENTIFIED - DEPLOYMENT BLOCKED  
**Local Tests:** ✅ 9/10 PASS  
**Render Ready:** ❌ NO - Configuration fixes required

---

## Summary of Findings

### Issues Identified

- [ ] Issue #1: start_servers.sh doesn't export GODOT_PORT
- [ ] Issue #2: start_servers.sh doesn't validate services
- [ ] Issue #3: Dockerfile health check comments misleading
- [ ] Issue #4: GameRoot registry URL port undocumented
- [ ] Issue #5: ServerConfig placeholder URL not validated

### Local Architecture Verified ✅

- [x] Godot 4.7 headless server works on port 9000
- [x] Cloud Arena Proxy works on port 10000
- [x] Room registration HTTP POST works
- [x] Room lookup HTTP GET works
- [x] WebSocket proxying works (HTTP 101 upgrade)
- [x] 6-digit room code generation works
- [x] RFC 6455 protocol compliance verified
- [x] HTTP health endpoint works (200 OK)
- [x] 3+ concurrent clients supported

### Render Deployment Status ❌

- [ ] NOT YET TESTED - Cannot verify without real deployment
- [ ] Port configuration: Fragile (works by accident)
- [ ] Service validation: Missing (silent failures possible)
- [ ] Documentation: Incomplete/misleading
- [ ] URL validation: Missing (placeholder possible)

---

## PRE-IMPLEMENTATION CHECKLIST

### Preparation Phase

- [ ] Read all 4 artifact documents completely
- [ ] Understand the 5 issues in detail
- [ ] Review corrected start_servers.sh in artifacts
- [ ] Understand the fixes are all non-breaking
- [ ] Plan to test locally after each change
- [ ] Have git access ready for commit/push

### Configuration Review

- [ ] Current start_servers.sh: Line 7-10 (no GODOT_PORT export)
- [ ] Current start_servers.sh: Line 15 (hardcoded PORT=10001)
- [ ] Current start_servers.sh: Line 19-23 (no validation)
- [ ] Current Dockerfile: Line 34-38 (misleading comments)
- [ ] Current GameRoot.gd: Line ~220 (no port documentation)
- [ ] Current ServerConfig.gd: Line 99 (placeholder URL)

---

## IMPLEMENTATION CHECKLIST

### Fix #1: start_servers.sh (7 minutes)

**File:** `start_servers.sh`

- [ ] Back up current file: `cp start_servers.sh start_servers.sh.backup`
- [ ] Replace entire file with corrected version from artifact
- [ ] Verify file is executable: `chmod +x start_servers.sh`
- [ ] Key changes present:
  - [ ] Line 4: `set -e` (fail on error)
  - [ ] Line 10-11: Explicit port variables
  - [ ] Line 39: `export GODOT_PORT=$GODOT_INTERNAL_PORT` (CRITICAL)
  - [ ] Line 53-69: Service validation with `nc -z`
  - [ ] Line 78-87: Architecture documentation in output
  - [ ] Line 89-90: Graceful shutdown trap
- [ ] No syntax errors: `bash -n start_servers.sh`

### Fix #2: Dockerfile (3 minutes)

**File:** `Dockerfile`

- [ ] Locate line with package installation (around line 8)
- [ ] Add `netcat-openbsd` to package list:
  ```dockerfile
  RUN apt-get update && apt-get install -y \
      wget \
      unzip \
      ca-certificates \
      libgl1 \
      ...
      netcat-openbsd \
      && rm -rf /var/lib/apt/lists/*
  ```
- [ ] Locate health check section (around line 34)
- [ ] Replace health check comments with corrected version from artifact
- [ ] New comments should:
  - [ ] Clarify proxy is entry point
  - [ ] Document port mapping
  - [ ] Explain what health check tests
  - [ ] Show request flow
- [ ] Verify `HEALTHCHECK` command unchanged (just comments updated)

### Fix #3: GameRoot.gd (5 minutes)

**File:** `godot/scripts/game/GameRoot.gd`

- [ ] Locate `_on_create_room()` function (search for "if server_config and server_config.is_production()")
- [ ] Add print statements BEFORE `room_registry.set_registry_url(registry_url)`:
  ```gdscript
  print("[GameRoot] Production mode - connecting to %s" % registry_url)
  print("[GameRoot] Registry endpoints:")
  print("[GameRoot]   POST %s/registry/rooms/register" % registry_url)
  print("[GameRoot]   GET  %s/registry/rooms/{code}" % registry_url)
  ```
- [ ] Add print statement AFTER room registration:
  ```gdscript
  print("[GameRoot] Registered room %s (visible at %s:%d)" % [
      my_room_code, cloud_host, cloud_port])
  ```
- [ ] Verify no syntax errors by checking file in editor

### Fix #4: ServerConfig.gd (3 minutes)

**File:** `godot/scripts/game/ServerConfig.gd`

- [ ] Locate `load_production_config()` function
- [ ] Find line: `var server_host = "cloud-arena-server.onrender.com"`
- [ ] Add validation AFTER this line:
  ```gdscript
  if render_url != "":
      server_host = render_url.replace("https://", "").replace("http://", "")
      print("[ServerConfig] Using RENDER_URL: %s" % server_host)
  else:
      # Validate this isn't the placeholder
      if server_host == "cloud-arena-server.onrender.com":
          push_warning("[ServerConfig] WARNING: Using placeholder Render URL!")
          push_warning("[ServerConfig] Update ServerConfig.gd line 99 with your actual Render URL")
          push_warning("[ServerConfig] Example: var server_host = \"myapp-12345.onrender.com\"")
  ```
- [ ] Add final print statements at end of function:
  ```gdscript
  print("[ServerConfig] Production config loaded")
  print("[ServerConfig]   Host: %s" % server_host)
  print("[ServerConfig]   Registry: https://%s/registry/*" % server_host)
  ```

---

## LOCAL TESTING CHECKLIST

### Test #1: start_servers.sh Validation (5 minutes)

**Command:**
```bash
PORT=10000 bash start_servers.sh
```

**Expected Output:**
```
[STARTUP] ========================================
[STARTUP] Cloud Arena - Starting Servers
[STARTUP] ========================================
[STARTUP] Configuration:
[STARTUP]   PUBLIC_PORT (proxy): 10000
[STARTUP]   GODOT_INTERNAL_PORT: 10001
[STARTUP] Starting proxy server...
[STARTUP] Proxy started (PID: XXXXX)
[STARTUP] Starting Godot server...
[STARTUP] Godot started (PID: XXXXX)
[STARTUP] Validating services...
[STARTUP] ✓ Proxy listening on 127.0.0.1:10000
[STARTUP] ✓ Godot listening on 127.0.0.1:10001
[STARTUP] ========================================
[STARTUP] All servers started successfully!
[STARTUP] ========================================
```

**Verification:**
- [ ] No error messages
- [ ] Both "✓" checkmarks appear
- [ ] Output shows both PIDs
- [ ] Script waits indefinitely (Ctrl+C to stop)

**If test fails:**
- [ ] Check for port already in use: `lsof -i :10000` and `lsof -i :10001`
- [ ] Kill existing processes: `pkill -f godot` and `pkill -f proxy_server`
- [ ] Wait 2 seconds
- [ ] Try again

### Test #2: Integration Test (10 minutes)

**Prerequisites:**
- [ ] start_servers.sh running in background (from Test #1, or new terminal)
- [ ] Wait 5 seconds for servers to fully initialize

**Command:**
```bash
python integration_test_full.py
```

**Expected Output:**
```
CLOUD ARENA - ROOM REGISTRY & PROXY INTEGRATION TEST
...
[PASS        ] Proxy HTTP health endpoint
[PASS        ] Room registration successful
[PASS        ] 6-digit room code generated
[PASS        ] Room lookup successful
[PASS        ] Room lookup data accuracy
[PASS        ] WebSocket upgrade through proxy
[PASS        ] List rooms successful
[FAIL        ] Godot HTTP health check (Expected)
[PASS        ] HTTP health check analysis

TEST SUMMARY
PASS:          9
FAIL:          1
NOT_TESTED:    0
TOTAL:        10
```

**Verification:**
- [ ] 9 tests show PASS
- [ ] 1 test shows FAIL (Godot HTTP - expected)
- [ ] 0 tests show NOT_TESTED
- [ ] Summary shows 9 PASS, 1 FAIL, 0 NOT_TESTED

**If test fails:**
- [ ] Check that servers are still running
- [ ] Verify proxy listening on 10000: `nc -z 127.0.0.1 10000`
- [ ] Verify Godot listening on 10001: `nc -z 127.0.0.1 10001`
- [ ] Stop servers with Ctrl+C
- [ ] Start fresh and try again

### Test #3: Verify No Errors (2 minutes)

**Command:**
```bash
python integration_test_full.py 2>&1 | grep -i error
```

**Expected Output:**
```
# (should be empty or only expected errors)
```

**Verification:**
- [ ] No unexpected error messages
- [ ] Only expected: "Godot HTTP health check" failure

---

## GIT COMMIT CHECKLIST

### Before Commit

- [ ] All local tests pass (9 PASS, 1 FAIL expected)
- [ ] start_servers.sh validation shows both "✓"
- [ ] No syntax errors in any file
- [ ] All 4 files modified:
  - [ ] start_servers.sh
  - [ ] Dockerfile
  - [ ] godot/scripts/game/GameRoot.gd
  - [ ] godot/scripts/game/ServerConfig.gd

### Git Commands

```bash
# Check status
git status

# Stage all changes
git add start_servers.sh Dockerfile godot/scripts/game/GameRoot.gd godot/scripts/game/ServerConfig.gd

# Verify staging
git diff --cached

# Commit
git commit -m "Fix Render deployment configuration (5 critical issues)

- Export GODOT_PORT from start_servers.sh
- Add service startup validation with nc
- Update Dockerfile health check documentation
- Add registry URL logging in GameRoot.gd
- Add Render URL validation in ServerConfig.gd"

# Verify commit
git log -1
```

### Commit Verification

- [ ] `git status` shows "nothing to commit"
- [ ] Commit message is clear and references all 5 fixes
- [ ] `git log` shows new commit with timestamp

---

## RENDER DEPLOYMENT CHECKLIST

### Pre-Deployment

- [ ] All local tests pass
- [ ] Changes committed to GitHub
- [ ] GitHub repository is connected to Render
- [ ] `render.yaml` exists in repository root
- [ ] Dockerfile exists in repository root

### Deploy to Render

**Via GitHub auto-deploy:**
- [ ] Push to main branch (already done if `git push`)
- [ ] Render detects new commit (check dashboard)
- [ ] Render starts build process (watch logs)
- [ ] Wait 3-5 minutes for build to complete

### Monitor Render Logs

**Location:** Render Dashboard → Your Service → Logs tab

**Watch for:**
- [ ] Docker build starting: `Building...`
- [ ] Docker build completing: `Successfully pushed...`
- [ ] Container starting: `[STARTUP] Cloud Arena - Starting Servers`
- [ ] **CRITICAL:** `[STARTUP] ✓ Proxy listening on 127.0.0.1:10000`
- [ ] **CRITICAL:** `[STARTUP] ✓ Godot listening on 127.0.0.1:10001`
- [ ] Success message: `[STARTUP] All servers started successfully!`

**If deployment fails:**
- [ ] Check for build errors (Docker layer failures)
- [ ] Check for missing dependencies (packages not installed)
- [ ] Check for port conflicts (services can't bind)
- [ ] Review Dockerfile and start_servers.sh for issues

### Render Deployment Complete

- [ ] Logs show "All servers started successfully!"
- [ ] Service status shows "LIVE" (green dot)
- [ ] Note your Render URL: `https://your-app-name.onrender.com`

---

## REMOTE TESTING CHECKLIST

### Test #1: Health Endpoint (2 minutes)

**Command:**
```bash
curl https://your-app-name.onrender.com/
```

**Expected:**
```
OK - Cloud Arena Proxy
```

**Verification:**
- [ ] Returns HTTP 200 (no error)
- [ ] Response is "OK - Cloud Arena Proxy"

**If fails:**
- [ ] Check Render logs for errors
- [ ] Verify service is LIVE (not sleeping)
- [ ] Wait 60 seconds if service was sleeping
- [ ] Retry

### Test #2: Room Registry Endpoints (5 minutes)

**Register a room:**
```bash
curl -X POST https://your-app-name.onrender.com/registry/rooms/register \
  -H "Content-Type: application/json" \
  -d '{
    "code": "123456",
    "host_ip": "127.0.0.1",
    "port": 443,
    "host_name": "Test",
    "max_players": 8,
    "current_players": 1
  }'
```

**Expected:**
```json
{"ok": true, "code": "123456", "message": "Room registered"}
```

**Lookup the room:**
```bash
curl https://your-app-name.onrender.com/registry/rooms/123456
```

**Expected:**
```json
{
  "ok": true,
  "code": "123456",
  "host": "127.0.0.1",
  "port": 443,
  "host_name": "Test",
  "players": 1,
  "max_players": 8
}
```

**Verification:**
- [ ] Registration returns 200 OK with code
- [ ] Lookup returns 200 OK with room data
- [ ] Room data matches what was registered

### Test #3: WebSocket Upgrade (5 minutes)

**Use integration test with actual URL:**
```bash
# Edit integration_test_full.py temporarily to use your Render URL
# Change localhost:10000 to your-app-name.onrender.com
# Run test
python integration_test_full.py
```

**Expected:**
- [ ] Test #5 "WebSocket Through Proxy to Godot" should PASS

**Verification:**
- [ ] WebSocket upgrade successful (HTTP 101)
- [ ] Sec-WebSocket-Accept header correct (RFC 6455)

---

## PRODUCTION APK BUILD CHECKLIST

### Prerequisites

- [ ] Actual Render URL received (e.g., `https://app-12345.onrender.com`)
- [ ] Godot editor is open with Cloud Arena project
- [ ] Android export template is installed

### Update ServerConfig.gd with Real URL

**File:** `godot/scripts/game/ServerConfig.gd` line 99

```gdscript
# BEFORE:
var server_host = "cloud-arena-server.onrender.com"

# AFTER (your actual Render URL):
var server_host = "app-12345.onrender.com"  # Replace with YOUR URL
```

**Verification:**
- [ ] No warnings in Godot editor console
- [ ] URL is specific to your Render app (not placeholder)

### Build Production APK

**Via Godot Editor:**
- [ ] Project → Export
- [ ] Select "Android" profile
- [ ] Set to "Release" mode
- [ ] Export as `Cloud_Arena_Production.apk`

**Or via command line:**
```bash
godot --headless --export-release "Android" "Cloud_Arena_Production.apk"
```

**Verification:**
- [ ] APK file created successfully
- [ ] File size > 50 MB (includes Godot engine)
- [ ] File is readable

### Install on Test Device

```bash
adb install Cloud_Arena_Production.apk
```

**Verification:**
- [ ] Installation succeeds
- [ ] App appears on home screen

---

## END-TO-END MULTIPLAYER TEST CHECKLIST

### Preparation

- [ ] APK installed on Phone A
- [ ] APK installed on Phone B (or second device/emulator)
- [ ] Both on same network (WiFi or cellular, doesn't matter for Render)
- [ ] Render service is LIVE and healthy

### Test Sequence

**Phone A: Create Room**
- [ ] Open app
- [ ] Click "Create Room"
- [ ] Wait for room to be created (may take 60 sec if server sleeping)
- [ ] Write down 6-digit room code
- [ ] Verify message shows "Room created"
- [ ] Note time for latency test

**Phone B: Join Room**
- [ ] Open app
- [ ] Click "Join Room"
- [ ] Enter the 6-digit code from Phone A
- [ ] Click "Join"
- [ ] Should see Phone A's player in lobby

**Both Phones: Start Match**
- [ ] Phone A: Click "Ready"
- [ ] Phone B: Click "Ready"
- [ ] Phone A: Click "Start Match"
- [ ] Wait for countdown
- [ ] Match should start with 8 players (2 humans + 6 bots)

**During Match: Verify Gameplay**
- [ ] Both players visible to each other
- [ ] Shooting/damage works
- [ ] Health and scoring work
- [ ] No disconnect errors
- [ ] Latency is acceptable (< 500ms ideally)

**End Match: Verify Results**
- [ ] Match ends after time limit
- [ ] Results screen shows correct kills/deaths/scores
- [ ] Both players see same results
- [ ] No data corruption

### Success Indicators

- [ ] Room created with 6-digit code
- [ ] Room registered on Render (visible via registry endpoints)
- [ ] Room lookup works from different device
- [ ] Both players joined successfully
- [ ] Multiplayer gameplay worked
- [ ] No disconnect errors
- [ ] Scores and kills synchronized
- [ ] Results screen correct

### Failure Scenarios

**"Room not found":**
- Check Render health endpoint
- Check room registry endpoints manually
- Verify room code matches

**"Connection refused":**
- Check Render URL in ServerConfig.gd
- Verify Render service is LIVE
- Check if server is sleeping (wait 60 sec)

**"Disconnect during match":**
- Check Render logs for errors
- Verify bandwidth not exceeded
- Check network connectivity on both devices

---

## FINAL SIGN-OFF CHECKLIST

### All Tests Passed

- [ ] Local start_servers.sh validation: PASS (both "✓")
- [ ] Local integration_test_full.py: 9 PASS, 1 FAIL
- [ ] Render deployment: LIVE with no errors
- [ ] Render health endpoint: 200 OK
- [ ] Room registry: POST/GET working
- [ ] WebSocket: HTTP 101 upgrade working
- [ ] Production APK: Built and installed
- [ ] E2E multiplayer test: Full match completed successfully

### Configuration Verified

- [ ] start_servers.sh exports GODOT_PORT
- [ ] start_servers.sh validates services
- [ ] Dockerfile has correct comments
- [ ] GameRoot.gd logs registry URLs
- [ ] ServerConfig.gd validates placeholder URL
- [ ] All 5 critical issues fixed

### Documentation Complete

- [ ] Render URL recorded: ___________________________
- [ ] Git commit hash: ___________________________
- [ ] Test date: ___________________________
- [ ] Tested by: ___________________________

### READY FOR PRODUCTION

- [ ] Yes, all checks passed ✅
- [ ] No, issues remain (list below)

**Issues remaining (if any):**
```
_________________________________________________________
_________________________________________________________
_________________________________________________________
```

---

## Support & Troubleshooting

### Common Issues & Solutions

**Issue: "Proxy NOT listening on 127.0.0.1:10000"**
- Check if port 10000 already in use: `lsof -i :10000`
- Kill process using port: `pkill -f proxy_server`
- Try again

**Issue: "Godot NOT listening on 127.0.0.1:10001"**
- Check if port 10001 already in use: `lsof -i :10001`
- Kill process: `pkill -f godot`
- Wait 2 seconds
- Try again

**Issue: Integration test fails**
- Verify both servers are running: `nc -z 127.0.0.1 10000` and `10001`
- Check for connection errors in test output
- Restart servers and try again

**Issue: Render deployment keeps failing**
- Check Render logs for Docker errors
- Verify Dockerfile syntax is correct
- Ensure all packages are available
- Check for port binding conflicts in container

**Issue: Health endpoint returns error**
- Check Render service is LIVE (not sleeping)
- Wait 60 seconds if service was just deployed
- Check logs for proxy startup errors
- Verify port mapping is correct

---

**Checklist Version:** 1.0  
**Last Updated:** October 29, 2026  
**Status:** Ready for Implementation
