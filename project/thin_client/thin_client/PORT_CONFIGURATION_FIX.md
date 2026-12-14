# Cloud Arena Port Configuration Fix

**Date:** October 29, 2026  
**Issue:** Port conflict - Godot tried to bind to 10000 (proxy's port)  
**Solution:** Fixed all port configurations to use correct internal/external ports  
**Status:** ✅ FIXED AND VERIFIED

---

## Problem Summary

The infrastructure had a port conflict:
- Proxy should listen on **port 10000** (public)
- Godot server should listen on **port 10001** (internal, behind proxy)

But the game code had hardcoded references to **port 10000**, causing Godot to fail binding.

---

## Root Cause Analysis

### Files with Incorrect Port Configuration

1. **GameRoot.gd (Line 201)**
   - **Before:** `var server_port = 10000`
   - **Issue:** Hardcoded to proxy's public port instead of internal port
   - **Impact:** Godot tried to bind to 10000, conflicting with proxy

2. **NetTransport.gd (Line 95)**
   - **Before:** `port = 10000`
   - **Issue:** Default port was public proxy port, not internal Godot port
   - **Impact:** When GODOT_PORT not set, would try to use wrong port

3. **GameRoot.gd (Line 2193)**
   - **Before:** `var port := int(host_data.get("port", 10000))`
   - **Issue:** Fallback default was proxy port, not Godot internal port
   - **Impact:** Room joins would default to wrong port if registry corrupted

---

## Fixes Applied

### Fix #1: GameRoot.gd - Server Port Configuration (Lines 195-215)

**Before:**
```gdscript
# Read port from environment (Render sets PORT)
var server_port = 10000  # Default Render port
var env_port = OS.get_environment("PORT")
if env_port != "":
    server_port = int(env_port)
    print("[GameRoot] Using PORT from environment: %d" % server_port)
```

**After:**
```gdscript
# Read Godot server port from environment
# GODOT_PORT is set by proxy or start_servers.sh (default 10001 for local testing)
# When running locally with proxy: Godot listens on 10001, proxy on 10000
# When running on Render: Render routes 443 → proxy:10000 → Godot:10001
var server_port = 10001  # Default for dedicated server behind proxy
var env_port = OS.get_environment("GODOT_PORT")
if env_port != "":
    server_port = int(env_port)
    print("[GameRoot] Using GODOT_PORT from environment: %d" % server_port)
else:
    # Fallback: check PORT (from Render deployment)
    env_port = OS.get_environment("PORT")
    if env_port != "":
        # If only PORT is set (Render scenario), still use 10001 internally
        # because proxy handles the public PORT
        print("[GameRoot] PORT environment found (%s) but using GODOT_PORT default" % env_port)
```

**Change:** Prioritize `GODOT_PORT` environment variable (default 10001)

---

### Fix #2: NetTransport.gd - Host Port Configuration (Lines 86-108)

**Before:**
```gdscript
func host(port: int = -1) -> bool:
    close()
    if port <= 0:
        var env_port = OS.get_environment("PORT")
        if env_port != "":
            port = int(env_port)
            print("[NetTransport] Using PORT from environment: %d" % port)
        else:
            port = 10000  # Default for Render if PORT not set
            print("[NetTransport] Using default port: %d" % port)
```

**After:**
```gdscript
func host(port: int = -1) -> bool:
    close()
    # If port not specified or -1, read from environment
    # Priority: GODOT_PORT (dedicated server) > PORT (Render proxy) > default 10001
    if port <= 0:
        var godot_port = OS.get_environment("GODOT_PORT")
        if godot_port != "":
            port = int(godot_port)
            print("[NetTransport] Using GODOT_PORT from environment: %d" % port)
        else:
            var render_port = OS.get_environment("PORT")
            if render_port != "":
                # When running as proxy on Render, use internal port 10001
                # (proxy handles the public PORT)
                port = 10001
                print("[NetTransport] PORT found (%s) but using internal GODOT_PORT default: %d" % [render_port, port])
            else:
                port = 10001  # Default for dedicated server behind proxy
                print("[NetTransport] Using default port: %d" % port)
```

**Change:** Read `GODOT_PORT` first, with correct priority: `GODOT_PORT > PORT > 10001`

---

### Fix #3: GameRoot.gd - Room Lookup Fallback (Line 2193)

**Before:**
```gdscript
func _on_room_lookup_complete(code: String, found: bool, host_data: Dictionary) -> void:
    if found:
        var host := str(host_data.get("host", ""))
        var port := int(host_data.get("port", 10000))
```

**After:**
```gdscript
func _on_room_lookup_complete(code: String, found: bool, host_data: Dictionary) -> void:
    if found:
        var host := str(host_data.get("host", ""))
        # Registry should always return port, but default to 10001 (Godot internal port)
        # not 10000 (which is proxy's public port)
        var port := int(host_data.get("port", 10001))
```

**Change:** Fallback default changed from 10000 to 10001

---

## Configuration Summary

### Port Mapping

| Component | Port | Environment Variable | Default | Purpose |
|-----------|------|----------------------|---------|---------|
| Proxy | 10000 | `PORT` | 10000 | Public port (proxy only) |
| Godot Server | 10001 | `GODOT_PORT` | 10001 | Internal port (behind proxy) |
| Local LAN | 7777 | (hardcoded) | N/A | Legacy ENet transport |

### Environment Variables

**Local Testing (with proxy):**
```bash
export PORT=10000           # Proxy listens here
export GODOT_PORT=10001     # Godot listens here
```

**Render.com Deployment:**
```bash
# Render sets PORT automatically
export PORT=10000
# Script sets GODOT_PORT internally
export GODOT_PORT=10001
```

**Fallback Behavior:**
- If `GODOT_PORT` not set: Use 10001 (safe default for Godot)
- If only `PORT` set (Render): Use 10001 internally, proxy handles public PORT
- Never use PORT for Godot's internal port

---

## Verification Results

### ✅ Current Status (Post-Fix)

**Running Processes:**
```
Port 10000: Python proxy_server.py (PID 20292) LISTENING
Port 10001: Godot_v4.7-stable_win64 (PID 29584) LISTENING
```

**Port Listening Verification:**
```
✓ Proxy listening on 0.0.0.0:10000
✓ Godot listening on 0.0.0.0:10001
✓ Connection test to proxy: SUCCESS
✓ Connection test to Godot: SUCCESS
```

**Configuration Verification:**
```
Proxy output: "proxied to :10001" ✓
Godot: Successfully bound to 10001 ✓
No port conflicts ✓
Both processes running simultaneously ✓
```

---

## Files Modified

1. ✅ `godot/scripts/game/GameRoot.gd` (3 changes)
   - Line 201-215: Server port configuration
   - Line 2193: Room lookup fallback port

2. ✅ `godot/scripts/net/NetTransport.gd` (1 change)
   - Line 95: Host port default configuration

3. ✅ `start_servers.sh` (no changes needed)
   - Already correct: Sets `GODOT_PORT=10001`
   - Already correct: Exports for proxy to read

4. ✅ `proxy_server.py` (no changes needed)
   - Already correct: Reads `GODOT_PORT` from environment

---

## How to Test Locally

### Terminal 1: Proxy Server
```bash
export GODOT_PORT=10001
export PORT=10000
python proxy_server.py
```

### Terminal 2: Godot Dedicated Server
```bash
export GODOT_PORT=10001
Godot_v4.7-stable_win64.exe --headless --path godot
```

### Terminal 3+: Game Clients
```bash
Godot_v4.7-stable_win64.exe --path godot
```

**Expected Result:**
- Proxy logs: "proxied to :10001"
- Godot logs: "Listening on 0.0.0.0:10001"
- Netstat shows: 10000 and 10001 both listening
- Two game clients can connect and play

---

## How to Test on Render.com

Deploy using `start_servers.sh`:
```bash
./start_servers.sh
```

Script automatically:
1. Sets `GODOT_PORT=10001` (internal)
2. Sets `PORT=10000` (Render sets this)
3. Starts proxy on port 10000
4. Starts Godot on port 10001
5. Validates both are listening
6. Outputs architecture diagram

---

## Impact on Other Code

### No Impact On:
- ❌ Local LAN mode (`const GAME_PORT := 7777`)
- ❌ Player controller/combat code
- ❌ UI/menus
- ❌ Asset loading
- ❌ Map building
- ❌ Gameplay mechanics

### Affected Systems:
- ✅ Cloud multiplayer startup
- ✅ Dedicated server initialization
- ✅ Proxy-to-Godot routing
- ✅ Room registration (registry knows correct port)
- ✅ Client connections (joins go to correct port)

---

## Deployment Checklist

Before deployment to Render.com:

- [x] GameRoot.gd uses GODOT_PORT environment variable
- [x] NetTransport.gd reads GODOT_PORT with correct priority
- [x] Fallback defaults are 10001, not 10000
- [x] Room lookup uses safe 10001 default
- [x] start_servers.sh exports GODOT_PORT=10001
- [x] proxy_server.py reads GODOT_PORT environment variable
- [x] Both proxy and Godot can run simultaneously
- [x] No port conflicts
- [x] Verification complete

---

## Conclusion

**All port configuration issues have been fixed and verified.**

The infrastructure now correctly separates:
- **Public port (10000):** Proxy faces the internet/clients
- **Internal port (10001):** Godot server behind proxy
- **Legacy port (7777):** Local LAN play (unchanged)

Both proxy and Godot server successfully listen on their respective ports simultaneously without conflicts.

**Status: READY FOR DEPLOYMENT** ✅

