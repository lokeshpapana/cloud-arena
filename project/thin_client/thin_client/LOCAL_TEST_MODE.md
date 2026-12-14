# Cloud Arena - Local Test Mode

**Purpose:** Test multiplayer locally using proxy on port 10000 and Godot server on port 10001  
**Configuration:** Automatic - defaults to localhost  
**Status:** Ready for testing

---

## Quick Start

### Step 1: Start Infrastructure (3 terminals)

**Terminal 1 - Proxy Server:**
```powershell
cd C:\Users\rdeek\Desktop\sem5\cloud\project\thin_client\thin_client
$env:GODOT_PORT=10001
$env:PORT=10000
python proxy_server.py
```

Expected output:
```
[PROXY] Cloud Arena Proxy Server
[PROXY] Port: 10000
[PROXY] Registry: /registry/*
[PROXY] Game WebSocket: / (proxied to :10001)
[PROXY] Ready!
```

**Terminal 2 - Godot Game Server:**
```powershell
cd C:\Users\rdeek\Desktop\sem5\cloud\project\thin_client\thin_client
$env:GODOT_PORT=10001
& ".\Godot_v4.7-stable_win64.exe\Godot_v4.7-stable_win64.exe" --headless --path godot
```

Expected: Godot initializes silently (headless mode)

---

### Step 2: Launch Client(s)

**Option A: PowerShell Script (Easiest)**

**Terminal 3 - Client 1:**
```powershell
cd C:\Users\rdeek\Desktop\sem5\cloud\project\thin_client\thin_client
.\launch_local_client.ps1
```

**Terminal 4 - Client 2 (optional, for multiplayer test):**
```powershell
cd C:\Users\rdeek\Desktop\sem5\cloud\project\thin_client\thin_client
.\launch_local_client.ps1
```

---

**Option B: Direct Command**

**Terminal 3 - Client 1:**
```powershell
cd C:\Users\rdeek\Desktop\sem5\cloud\project\thin_client\thin_client
& ".\Godot_v4.7-stable_win64.exe\Godot_v4.7-stable_win64.exe" --path godot --local
```

The `--local` flag tells ServerConfig to use development mode (localhost proxy).

---

## Configuration

### Automatic Configuration (Default)

When client launches, ServerConfig.gd automatically:

1. **Detects launch mode:**
   - If `--local` flag: Use DEVELOPMENT environment
   - If `--production` flag: Use PRODUCTION environment
   - Default (no flag): Uses DEVELOPMENT

2. **Development mode (--local):**
   ```
   Registry:  http://127.0.0.1:10000/registry
   WebSocket: ws://127.0.0.1:10001
   ```

3. **Production mode (--production):**
   ```
   Registry:  https://cloud-arena-server.onrender.com/registry
   WebSocket: wss://cloud-arena-server.onrender.com
   ```

---

## Testing: Create Room

1. Launch client #1 with `--local`
2. Click **CREATE ROOM**
3. Enter player name (e.g., "Player1")
4. Select avatar
5. Click **CREATE ROOM** button

**Expected Result:**
- Menus show: "Room registered! Share code XXXXXX with friends"
- 6-digit code displayed
- Status shows "LOBBY" with 1/8 players
- Server logs show:
  ```
  [GameRoot] Registering room on registry: http://127.0.0.1:10000
  [GameRoot] Game server location: 127.0.0.1:10001
  [GameRoot] Registry endpoints:
  [GameRoot]   POST http://127.0.0.1:10000/register
  [GameRoot]   GET  http://127.0.0.1:10000/{code}
  ```

---

## Testing: Join Room

1. Launch client #2 with `--local`
2. Click **JOIN ROOM**
3. Enter the 6-digit code from client #1
4. Enter player name (e.g., "Player2")
5. Select avatar (different from Player1)
6. Click **JOIN ROOM** button

**Expected Result:**
- Client #2 enters lobby
- Both clients show "2/8 players"
- Both can see each other's names and avatars
- Server logs show registry lookup succeeded

---

## Troubleshooting

### "Create Room" button doesn't work

**Check 1: Is proxy running?**
```powershell
netstat -ano | findstr 10000
# Should show: TCP 0.0.0.0:10000 LISTENING
```

**Check 2: Is Godot server running?**
```powershell
netstat -ano | findstr 10001
# Should show: TCP 0.0.0.0:10001 LISTENING
```

**Check 3: What URL is the client using?**
Look at client console output:
```
[GameRoot] Registering room on registry: http://127.0.0.1:10000
```

Should NOT show:
- `cloud-arena-server.onrender.com` (production placeholder)
- `0.0.0.0:7777` (old development port)

**Fix:** Restart client with `--local` flag

### Room creation shows error

The error message should now show actual error from proxy:
```
[RoomRegistry] Failed to send registration request: X
```

**Common errors:**
- **Connection refused (10000):** Proxy not running
- **Registry URL wrong:** Client not using `--local` flag
- **403/404 from proxy:** Proxy doesn't have /registry API

### Join Room says "Looking up room..." but times out

**Check:**
1. Is proxy logging registry lookups?
   ```
   [RoomRegistry] Looking up room XXXXXX
   ```

2. What URL is it using?
   ```
   [GameRoot] Looking up room XXXXXX on registry: http://127.0.0.1:10000
   ```

3. Check proxy logs for errors

---

## Connection Flow

### Room Creation (Local Test)

```
Client #1                 Proxy:10000            Godot:10001
│                         │                       │
├─ Click "Create Room" ───→│                       │
│                         ├─ POST /registry/rooms/register
│                         ├──────────────────────→│ (registers)
│                         ├─ {"code": "123456"} ←┤
│                         ├─ {"code": "123456"} ──→│
│                         │                       ├─ _net_snapshot
│ Show code "123456" ←────┤                       │
│                         │                       │
└─ Connected to room ◄────┴──── ws://127.0.0.1:10001
```

### Room Join (Local Test)

```
Client #2                 Proxy:10000            Godot:10001
│                         │                       │
├─ Enter code "123456" ───→│                       │
│                         ├─ GET /registry/rooms/123456
│                         │                       │
│                         ├─ {"host": "127.0.0.1", "port": 10001}
│ {"host": "127.0.0.1", ←┤                       │
│  "port": "10001"}       │                       │
│                         │                       │
└─ Connect to 10001 ◄─────────────────────────────│
                         ws://127.0.0.1:10001
```

---

## URL Mappings

### Local Test Mode (--local)

| Purpose | URL | Actual Endpoint |
|---------|-----|-----------------|
| Room Registry | `http://127.0.0.1:10000` | Proxy at port 10000 |
| Room Register | `POST /registry/rooms/register` | Proxy API |
| Room Lookup | `GET /registry/rooms/{code}` | Proxy API |
| WebSocket | `ws://127.0.0.1:10001` | Godot at port 10001 |
| Heartbeat | `POST /registry/rooms/heartbeat` | Proxy API |

### Production Mode (--production or no flag)

| Purpose | URL | Actual Endpoint |
|---------|-----|-----------------|
| Room Registry | `https://cloud-arena-server.onrender.com` | Render app |
| Room Register | `POST /registry/rooms/register` | Render proxy API |
| Room Lookup | `GET /registry/rooms/{code}` | Render proxy API |
| WebSocket | `wss://cloud-arena-server.onrender.com` | Render app (WSS) |

---

## Code Changes

### ServerConfig.gd

**Default environment:** Changed from `PRODUCTION` to `DEVELOPMENT`
```gdscript
var current_environment: ServerEnvironment = ServerEnvironment.DEVELOPMENT
```

**Development configuration:** Now uses local proxy
```gdscript
"monitor_api": {
    "base_url": "http://127.0.0.1:10000",  # Proxy
    "use_https": false,
},
"game_server": {
    "host": "127.0.0.1",
    "port": 10001,  # Local Godot server
    "use_wss": false,
},
```

**Launch flags:** Supports `--local` for quick testing
```
--local  → DEVELOPMENT (localhost proxy)
--production → PRODUCTION (Render.com)
```

### GameRoot.gd

**Create Room:** Now registers to proxy registry for both local and production
```gdscript
var registry_url = server_config.config.monitor_api.base_url
room_registry.set_registry_url(registry_url)
room_registry.register_room(...)
```

**Join Room:** Uses registry for all modes
```gdscript
var registry_url = server_config.config.monitor_api.base_url
room_registry.set_registry_url(registry_url)
room_registry.lookup_room(code)
```

---

## Verification Checklist

Before considering multiplayer "working":

- [ ] Proxy listening on port 10000
- [ ] Godot server listening on port 10001
- [ ] Client uses correct registry URL (not placeholder)
- [ ] "Create Room" returns 6-digit code
- [ ] 6-digit code appears in lobby
- [ ] Second client can join using code
- [ ] Both clients show 2/8 players
- [ ] "Start Match" loads game scene
- [ ] Both players visible on arena
- [ ] Movement syncs between clients
- [ ] Shooting/damage works
- [ ] Scores/kills synchronize

---

## Command Reference

| Command | Purpose |
|---------|---------|
| `.\launch_local_client.ps1` | Launch client in local mode (easiest) |
| `Godot... --path godot --local` | Launch client with local mode flag |
| `Godot... --path godot --production` | Launch client in production mode |
| `netstat -ano \| findstr 1000` | Check if ports 10000-10001 are listening |
| `python proxy_server.py` | Start proxy on port 10000 |
| `Godot... --headless --path godot` | Start server on port 10001 (headless) |

---

## Next Steps

After local testing works:

1. **Deploy to Render.com**
   - Push code to GitHub
   - Create Render service from GitHub
   - Update ServerConfig production URL

2. **Build Android APK**
   - Set production Render URL in export preset
   - Export as APK

3. **Test on Real Devices**
   - Install APK on 2+ Android devices
   - Test multiplayer over public internet

---

## Support

If multiplayer doesn't work:

1. Check all processes are running (3 terminals)
2. Verify ports 10000, 10001 are listening
3. Check client logs for actual error messages
4. Confirm client using `--local` flag
5. Look for connection/registration errors in proxy logs

