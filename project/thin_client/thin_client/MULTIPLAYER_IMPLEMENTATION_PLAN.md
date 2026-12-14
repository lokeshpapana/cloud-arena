# Multiplayer Implementation Plan - Phases 3-11

**Objective**: Transform Cloud Arena into a fully functional real online multiplayer FPS with server-authoritative architecture, no bots, and cross-platform support (Windows PC + Android).

**Current Status** (after Phase 2): Bot removal complete, human-only gameplay ready.

**Timeline**: 11 phases, each incrementally tested and verified.

---

## PHASE 3: Dedicated Game Server (Local Testing)

**Goal**: Godot game server runs independently, listens for client connections, manages game state.

### 3.1 Server Startup Configuration
**File**: `godot/scripts/game/ServerConfig.gd`

**Current state**: Reads environment variables for dev/prod mode

**Changes needed**:
```gdscript
# Add headless mode detection
var is_dedicated_server := DisplayServer.get_name() == "headless"

# In _ready():
if is_dedicated_server:
    _start_dedicated_server_mode()
    return  # Skip client UI initialization
```

**Expected environment variables**:
```
GODOT_PORT=10001              # Server listening port
GODOT_ENVIRONMENT=dev         # dev or production
REGISTRY_URL=http://localhost:10000/  # Room registry endpoint
LOG_LEVEL=info                # Logging verbosity
```

### 3.2 Server Game Loop (Modified GameRoot.gd)
**Current**: Runs locally, spawns player at cid=0

**Changes**:
```gdscript
func _ready_server() -> void:
    # Dedicated server: NO player, NO UI
    phase = Phase.MENU
    net_mode = "host"
    am_host = true
    menus.hide_all()  # Don't show menus
    hud.hide_all()    # Don't show HUD
    
    # Start listening for connections
    var port = int(OS.get_environment("GODOT_PORT") or "10001")
    if not net.host(port):
        push_error("Failed to start server on port %d" % port)
        get_tree().quit()
        return
    
    print("[Server] Listening on port %d" % port)
    print("[Server] Waiting for clients...")
```

### 3.3 Server-Side Game Controller
**New behavior**: Server doesn't have a local player (cid=0 reserved for first guest)

```gdscript
# When first player joins:
# - Guest becomes cid=1 (not 0)
# - Or: Server maintains cid=0 as "referee" role (position not rendered)

# When guests spawn:
func _accept_join(peer_id, hello, code, room) -> bool:
    # ... validate ...
    
    # Assign player ID
    var cid = _free_cid(room)  # First guest = 1, second = 2, etc.
    
    # Create server-side body for remote human
    var rb = PlayerController.new()
    rb.is_human = false  # Server-side, controlled by network input
    rb.net_controlled = true
    rb.input_provider = GameInput.Net.new()
    rb.setup(cid, int(d.get("team", 1)), ...)
    
    # Register and start ticking
    fighters.add_child(rb)
    _register(rb)
    
    # Send welcome with player ID assignment
    net.send_welcome(peer_id, {
        "proto": 1, "ok": true, "cid": cid, "team": rb.team_id,
        "seed": room["map_seed"], "mode": room["mode"],
        "code": code, "players": room["players"]
    })
```

### 3.4 Server Networking (NetTransport.gd)
**Current**: Can be host or client

**Verification**:
- [ ] `net.host(port)` creates WebSocketMultiplayerPeer listening on port
- [ ] Server responds to `_net_hello()` from peers
- [ ] Server sends `_net_welcome()` with player ID and match config
- [ ] Server broadcasts snapshots every 50ms

### 3.5 Testing: Local Single Server
**Setup**:
```bash
# Terminal 1: Start dedicated server
cd godot
godot --headless --path . &

# Terminal 2: Start client 1
godot --path . &  # GUI mode

# Terminal 3: Start client 2
godot --path . &  # GUI mode
```

**Test sequence**:
1. [ ] Server starts, prints "Listening on port 10001"
2. [ ] Client 1 runs, creates room "123456"
3. [ ] Client 1 shows lobby (waiting for guest)
4. [ ] Client 2 runs, joins code "123456"
5. [ ] Client 1 and Client 2 both see each other in lobby
6. [ ] Host starts match
7. [ ] Both clients see match countdown "3... 2... 1..."
8. [ ] Both clients enter PLAYING phase
9. [ ] Both can move, shoot, see damage/health updates
10. [ ] One kills the other, respawn works
11. [ ] Match ends, results show

**Success criteria**: Both clients fully synchronized, no crashes, no missing snapshots

---

## PHASE 4: Real Player Connections & Synchronization

**Goal**: Verify that multiple human players can connect, see each other, and exchange game state.

### 4.1 Player Spawning on Server
**Current issue**: Server-side player bodies need to exist for all connected players

**Solution**:
```gdscript
# In _accept_join():
# 1. Create PlayerController for remote human
# 2. Set is_human=false (don't render locally on server)
# 3. Set net_controlled=true (input comes from network)
# 4. Add to scene and physics simulation
```

### 4.2 Input Synchronization
**Direction**: Client → Server → All Clients

**Flow**:
```
Client 1 (player)
  ↓ presses W (move forward)
  ↓ send_input({move: [1, 0]})
Server
  ↓ receive _net_input()
  ↓ apply to remote body 1
  ↓ update position via physics
  ↓ include in next snapshot
All Clients
  ↓ receive snapshot
  ↓ update remote puppet position
  ↓ animate movement
```

**Verification**:
- [ ] Client sends input at 20Hz (50ms intervals)
- [ ] Server receives and applies to server-side body
- [ ] Server broadcasts snapshot including remote player position
- [ ] All clients interpolate smoothly between snapshots
- [ ] Input latency <100ms feels responsive

### 4.3 Shooting Synchronization
**Direction**: Client → Server (validation) → All Clients (effects)

**Flow**:
```
Client 1 shoots
  ↓ raycast locally (for instant feedback)
  ↓ send_fire(origin, direction, weapon_id)
Server
  ↓ validate rate (gap since last_fire_msec)
  ↓ validate origin (within 4m of server body)
  ↓ perform raycast on server
  ↓ if hit: deal_damage(), broadcast event
  ↓ send_shot() to all clients with hit positions
All Clients
  ↓ render tracer/impact effects
  ↓ no damage (server authoritative)
```

**Verification**:
- [ ] Client shoots, sees muzzle flash/tracer instantly
- [ ] Server validates and either confirms or denies
- [ ] Other clients see tracer fire from shooter's position
- [ ] Hits/misses validated on server, not clients

### 4.4 Health & Death Synchronization
**Direction**: Server → All Clients

**Flow**:
```
Server receives fire validation
  ↓ perform raycast
  ↓ if hit: target.apply_hit(dmg, shooter_id, headshot)
  ↓ if target.health.hp <= 0: _on_died()
  ↓ broadcast event {kind: "died", victim_id, killer_id}
All Clients
  ↓ receive event
  ↓ play death animation
  ↓ show kill notification
  ↓ update killfeed

Server dead_timers tick
  ↓ when timer reaches 0: _respawn(player_id)
  ↓ include respawn position in next snapshot
All Clients
  ↓ see player respawn at new location
  ↓ restore health to 100
```

**Verification**:
- [ ] Player takes damage, health bar updates
- [ ] Player dies, sees death animation
- [ ] Killer sees "+1" kill and "+1" score
- [ ] Dead player waits 3 seconds, respawns
- [ ] All clients see same death/respawn at same time

### 4.5 Testing: 2-Player Network Match
**Setup**: Same as Phase 3 (local server + 2 clients)

**Extended test sequence**:
1. [ ] Both clients in PLAYING
2. [ ] Client 1 moves forward (W)
3. [ ] Client 2 sees Client 1 moving in real-time
4. [ ] Client 1 aims at Client 2
5. [ ] Client 1 shoots (clicks fire)
6. [ ] Client 1 sees tracer, impact
7. [ ] Client 2 sees tracer coming from Client 1's direction
8. [ ] Client 2 takes damage (health bar drops)
9. [ ] Client 2 moves behind cover (crouch with C)
10. [ ] Client 1 shoots again, misses (no hit)
11. [ ] Client 2 shoots back, hits Client 1
12. [ ] Client 1 health drops
13. [ ] Client 1 dies
14. [ ] Client 1 sees death camera
15. [ ] Client 2 sees "+1 KILL" notification
16. [ ] After 3 seconds, Client 1 respawns at different spawn
17. [ ] Client 2 sees Client 1 respawn position
18. [ ] Match ends (time runs out or one team wins)

**Success criteria**: Full match playable, all events synchronized

---

## PHASE 5: Room Creation & Joining

**Goal**: Implement server-authoritative room management, player code-based joining, team assignment.

### 5.1 Room Creation Flow
**Current**: RoomManager creates room locally on host device

**Changes needed**:
```gdscript
func _on_create_room() -> void:
    # Create room on server
    var room = room_mgr.create_room(settings.player_name, settings.avatar_id)
    my_room_code = room["code"]
    my_pid = room["host_pid"]
    am_host = true
    
    # Register room on cloud registry
    room_registry.register_room(
        my_room_code,
        server_config.config.game_server.host,
        server_config.config.game_server.port,
        settings.player_name,
        RoomManager.MAX_PLAYERS,
        1  # current_players
    )
    
    # Connect to dedicated server as first guest (cid=1)
    # or as server if running headless
    if DisplayServer.get_name() == "headless":
        # We ARE the server, wait for guests
        net_mode = "host"
    else:
        # We're a client joining our own server
        # Actually, host should be on same machine...
        # For now: host runs locally, then connects as player
        pass
```

### 5.2 Room Joining Flow
**Current**: Code-based lookup via registry

**Enhanced**:
```gdscript
func _on_join_code(code: String) -> void:
    # Validate code format
    if not RoomManager.is_valid_code_format(code):
        menus.show_error("Invalid code (must be 6 digits)")
        return
    
    # Try local room first
    var local_res = room_mgr.join_room(code, settings.player_name, settings.avatar_id)
    if bool(local_res.get("ok", false)):
        # Same-device join (LAN)
        my_room_code = code
        my_pid = local_res["player"]["pid"]
        am_host = false
        menus.show_lobby(local_res["room"], my_pid, false)
        return
    
    # Not found locally, query registry
    var registry_url = server_config.config.monitor_api.base_url
    room_registry.set_registry_url(registry_url)
    room_registry.lookup_room(code)
    menus.join_error_message("Looking up room %s..." % code)

func _on_room_lookup_complete(code: String, found: bool, room_data: Dictionary) -> void:
    if not found:
        menus.show_error("Room %s not found" % code)
        return
    
    # Got server details from registry
    var server_ip = room_data.get("host", "")
    var server_port = room_data.get("port", 10001)
    
    # Connect to server
    _start_net_join(server_ip, int(server_port), code)
    menus.join_error_message("Connecting to %s:%d..." % [server_ip, server_port])
```

### 5.3 Player List & Team Assignment
**Server-side** (in RoomManager):
```gdscript
var players = room["players"]  # Array of {pid, name, team, is_host, cid, ...}

# Display to all clients
_broadcast_lobby()  # sends room data to all connected peers
```

**Client-side** (Menus.gd):
```gdscript
func show_lobby(room: Dictionary, my_pid: String, is_host: bool) -> void:
    var players = room.get("players", [])
    var team0 = players.filter(func(p): return p["team"] == 0)
    var team1 = players.filter(func(p): return p["team"] == 1)
    
    # Display roster
    update_lobby_ui(team0, team1, my_pid)
```

### 5.4 Ready/Start Logic
**Current**: Host clicks button to start match

**Enhanced**:
```gdscript
# Player ready status (via menu button)
func set_ready_toggled(ready: bool) -> void:
    room_mgr.set_ready(my_room_code, my_pid, ready)
    if net_mode == "client":
        net.send_ready()  # Notify server

# Server: collect ready states
func check_all_ready(room: Dictionary) -> bool:
    for player in room["players"]:
        if not bool(player.get("ready", false)):
            return false
    return true

# Host: start button available only if all ready or host is ready + others idle
func _on_host_start_match_button() -> void:
    if not am_host:
        return
    var room = room_mgr.get_room(my_room_code)
    if room_mgr.human_count(room) < 2:
        hud.show_error("Need at least 2 players")
        return
    
    start_net_host()  # Initiates countdown
```

### 5.5 Testing: Room Creation & Joining
**Setup**: Local server + 2 clients

**Test sequence**:
1. [ ] Client 1 (Host): Click "Create Room"
2. [ ] Host sees 6-digit code (e.g., "123456")
3. [ ] Registry updates: room registered on server
4. [ ] Client 2 (Guest): Click "Join"
5. [ ] Guest enters code "123456"
6. [ ] Guest: "Looking up room..."
7. [ ] Guest finds server address:port
8. [ ] Guest: "Connecting..."
9. [ ] Guest connects to server successfully
10. [ ] Host sees: "1 guest joined" in lobby
11. [ ] Guest sees: "Host is [name]" in lobby
12. [ ] Both see room configuration (players, teams, map seed)
13. [ ] Host clicks "Start Match"
14. [ ] Both see countdown "3... 2... 1..."
15. [ ] Both enter PLAYING
16. [ ] Match works (as per Phase 4)

**Success criteria**: Room code-based joining works, all players synchronized

---

## PHASE 6: Real Multiplayer Combat

**Goal**: Full combat system in multiplayer context with 4v4 (or any human count).

### 6.1 Combat Validation (Server-Authoritative)
**All damage decisions on server only**:
```gdscript
# Server: _on_net_fire(peer_id, fire_data)
func _on_net_fire(peer_id: int, fire_data: Dictionary) -> void:
    var cid = peer_pid_to_cid(peer_id)
    if cid < 0:
        return  # Unknown peer
    
    # Rate limiting
    var now_ms = Time.get_ticks_msec()
    if last_fire_msec.has(cid):
        var gap = now_ms - last_fire_msec[cid]
        if gap < weapon_fire_rate_ms:
            return  # Too soon, reject
    last_fire_msec[cid] = now_ms
    
    # Origin validation
    var shooter = combatants[cid]
    var origin = Vector3(fire_data.get("x", 0), fire_data.get("y", 0), fire_data.get("z", 0))
    var chest = shooter.global_position + Vector3(0, 1.3, 0)
    if origin.distance_to(chest) > 4.0:
        return  # Cheating: shot origin too far from player
    
    # Raycast on server
    var space = get_world_3d().direct_space_state
    var direction = Vector3(fire_data.get("dx", 0), fire_data.get("dy", 0), fire_data.get("dz", 0)).normalized()
    var query = PhysicsRayQueryParameters3D.create(origin, origin + direction * 100.0)
    var result = space.intersect_ray(query)
    
    if result.is_empty():
        # Miss
        net.send_shot({shots: [[origin, origin + direction * 100.0]]})
    else:
        # Hit
        var target_rid = result["rid"]
        var hit_pos = result["position"]
        # ... determine target, apply damage ...
        net.send_shot({shots: [[origin, hit_pos]], hits: [[target_id, dmg]]})
```

### 6.2 Abilities in Multiplayer
**All ability execution on server**:
```gdscript
# Client: Use ability
func use_ability() -> void:
    if net_mode == "client":
        net.send_ability({ability: "dash"})  # Request
    else:
        _execute_ability(my_pid, "dash")  # Host executes immediately

# Server: _on_net_ability(peer_id, req)
func _on_net_ability(peer_id: int, req: Dictionary) -> void:
    var cid = peer_pid_to_cid(peer_id)
    if cid < 0:
        return
    
    var ability = req.get("ability", "")
    _execute_ability(cid, ability)

func _execute_ability(cid: int, ability: String) -> void:
    var combatant = combatants[cid]
    if not combatant:
        return
    
    # Execute on server body
    match ability:
        "dash":
            Abilities.scout_dash(combatant.ability_state, combatant)
        "cloak":
            Abilities.ghost_cloak(combatant.ability_state, combatant)
        # ... etc ...
    
    # Broadcast to clients
    net.send_event({kind: "ability", player_id: cid, ability: ability})
```

### 6.3 Scoring & Statistics
**Server maintains match stats**:
```gdscript
# stats: {player_id: {name, team, kills, deaths, score}}
func _on_died(victim_id: int, killer_id: int) -> void:
    if stats.has(victim_id):
        stats[victim_id]["deaths"] += 1
    if stats.has(killer_id):
        stats[killer_id]["kills"] += 1
        stats[killer_id]["score"] += 1
    
    # Broadcast event
    net.send_event({
        kind: "killed",
        victim_id: victim_id,
        killer_id: killer_id,
        victim_name: stats[victim_id].get("name", "?"),
        killer_name: stats[killer_id].get("name", "?")
    })
```

### 6.4 Testing: 4v4 Combat
**Setup**: Local server + 4 clients (2v2 teams)

**Extended scenario**:
1. [ ] Team blue: Client 1, Client 2
2. [ ] Team red: Client 3, Client 4
3. [ ] All in PLAYING
4. [ ] Blue and red separate on opposite sides of map
5. [ ] Teams engage in combat
6. [ ] Kills registered correctly
7. [ ] Deaths respawn correctly
8. [ ] Abilities work in team context
9. [ ] Scores update in real-time for all players
10. [ ] Team wins calculated correctly
11. [ ] Results show correct final scores

**Success criteria**: 4v4 multiplayer combat fully functional

---

## PHASE 7: Two PC Clients (Real Network Testing)

**Goal**: Verify multiplayer works over actual separate network connections (not localhost).

### 7.1 Network Setup
**Configuration**:
- PC 1 (Server): Run dedicated server on network IP (not localhost)
- PC 2 (Host/Player): Create room on PC 1
- PC 3 (Guest): Join from room code lookup

**Server config**:
```
GODOT_PORT=10001
REGISTRY_URL=http://PC1_IP:8080/
GAME_SERVER_HOST=PC1_IP
GAME_SERVER_PORT=10001
```

### 7.2 Testing Protocol
**Test checklist**:
- [ ] Server listens on 0.0.0.0:10001
- [ ] PC 2 (Host) can find server on network (ping PC1_IP works)
- [ ] PC 2 creates room, registers on registry
- [ ] PC 2 creates player cid=1, spawns in arena
- [ ] PC 3 (Guest) looks up code on registry
- [ ] PC 3 finds server address
- [ ] PC 3 joins server, gets cid=2
- [ ] Both spawn at different locations
- [ ] Both see each other move in real-time
- [ ] Shooting works (hit detection)
- [ ] Damage synchronizes
- [ ] One client kills other, respawn works
- [ ] Match completes without disconnects

### 7.3 Network Troubleshooting
**Common issues**:
- Firewall blocking port 10001 → Allow inbound on port 10001
- NAT issues → Use public IP or port forwarding
- DNS not resolving PC1_IP → Use direct IP instead of hostname
- Registry not accessible → Check monitor API URL

---

## PHASE 8: Android Cross-Platform Connectivity

**Goal**: PC and Android clients can join same match.

### 8.1 Android Build Export
**Configure**:
- [ ] `godot/export_presets.cfg` has Android preset
- [ ] Android permissions: `INTERNET`, `CHANGE_NETWORK_STATE`
- [ ] Build APK: `godot --export "Android" build/cloud_arena.apk`

### 8.2 Input Handling (Mobile)
**Verify**:
- [ ] TouchUI active on Android
- [ ] Movement joystick works
- [ ] Aim (look around) works via swipe
- [ ] Shoot button fires weapon
- [ ] Crouch/prone buttons visible

### 8.3 Testing: PC + Android Same Match
**Setup**:
- PC: Run server on network
- PC/Android: Join same room code
- Both devices on same WiFi network

**Test sequence**:
1. [ ] PC creates room "123456"
2. [ ] Android: input code "123456"
3. [ ] Android joins successfully
4. [ ] Both spawn in arena
5. [ ] Both can see each other
6. [ ] PC can shoot Android (uses mouse)
7. [ ] Android can shoot PC (uses touch)
8. [ ] Damage/death works cross-platform
9. [ ] Network sync smooth on both platforms

**Success criteria**: PC and Android seamlessly multiplayer

---

## PHASE 9: Dedicated Server Deployment

**Goal**: Deploy game server to persistent hosting (Render.com or similar).

### 9.1 Docker Container
**Verify**:
- [ ] `Dockerfile` builds successfully
- [ ] `start_servers.sh` starts Godot and proxy
- [ ] Health check endpoint responds at `/`
- [ ] Server listens on PORT 10001 (or $PORT env var)

### 9.2 Cloud Platform Setup
**Render.com**:
- [ ] `render.yaml` configured
- [ ] Repository connected to Render
- [ ] Blueprint deploys: `cloud-arena-server` service
- [ ] Server gets public URL: `https://cloud-arena-server.onrender.com`
- [ ] WebSocket upgrades work (WSS on 443)

### 9.3 Player Connection to Cloud Server
**Client config**:
```
ENVIRONMENT=production
GAME_SERVER_HOST=cloud-arena-server.onrender.com
GAME_SERVER_PORT=443
```

**Client connection**:
```gdscript
# PC/Android detects production environment
var url = "wss://cloud-arena-server.onrender.com/"
var ws = WebSocketMultiplayerPeer.new()
ws.create_client(url)
```

### 9.4 Testing: Cloud Server Real Match
**Setup**:
- Dedicated server deployed on Render.com
- PC client on home network
- Android client on cellular or different WiFi
- Both find each other via cloud registry

**Test sequence**:
1. [ ] PC creates room → registers on cloud registry
2. [ ] Android looks up room on cloud registry
3. [ ] Android connects to cloud server (WSS)
4. [ ] Both players spawn
5. [ ] Match plays fully
6. [ ] Latency acceptable (<100ms)
7. [ ] No disconnects during 10-minute match

---

## PHASE 10: Website (Vercel)

**Goal**: Web-based lobby and room management on Vercel.

### 10.1 Landing Page
Features:
- Play (new player)
- Create Room (need manual code entry for now)
- Join Room (enter code)
- Leaderboards (if persistent storage added)

### 10.2 Room Management API (Vercel Functions)
Endpoints:
- `POST /api/rooms` - Create room (optional web-based)
- `GET /api/rooms/{code}` - Look up room (proxy to registry)
- `GET /api/rooms` - List active rooms

### 10.3 Testing: Web UI → Game
**Flow**:
1. [ ] User visits `https://cloud-arena.vercel.app/`
2. [ ] Clicks "Create Room"
3. [ ] Gets 6-digit code
4. [ ] Launches game client, creates room with same code
5. [ ] Guest user visits website
6. [ ] Enters code
7. [ ] Website redirects to: `godot://join/123456`
8. [ ] Game client opens and joins

---

## PHASE 11: Testing & Optimization

**Goal**: Verify all features work reliably, measure performance, optimize.

### 11.1 Real Network Testing
**Test matrix**:
| Scenario | PCs | Latency | Result |
|----------|-----|---------|--------|
| Local LAN | 2 | <5ms | Full sync |
| Home + Cellular | 2 | 10-50ms | Good responsiveness |
| Intercontinental | 2 | 100-200ms | Acceptable (not competitive) |
| 4v4 Cloud Server | 8 | Varies | Stability test |

### 11.2 Performance Profiling
**Metrics**:
- Bandwidth per client (target <500 Kbps)
- Server CPU usage (target <50%)
- Snapshot encode time (target <5ms)
- Input latency (target <50ms)

### 11.3 Stability Testing
**Run for 1 hour**:
- [ ] Multiple concurrent matches
- [ ] No memory leaks
- [ ] No disconnect bugs
- [ ] Scores recorded correctly

### 11.4 Final Deliverables
- [ ] Working Godot game project (Windows/Android export)
- [ ] Deployed cloud server on Render.com
- [ ] Website on Vercel
- [ ] Documentation and troubleshooting guide
- [ ] Testing report with measurements

---

## Success Criteria (All Phases)

✓ **Two real humans connect from separate devices**  
✓ **They join the same room using 6-digit code**  
✓ **They see each other moving in real-time**  
✓ **They can shoot each other**  
✓ **Damage and health synchronize correctly**  
✓ **Both clients see identical match state**  
✓ **PC and Android clients join same match**  
✓ **Empty slots remain empty (no bot auto-fill)**  
✓ **Online dedicated server works independently**  
✓ **System works over separate internet connections**  

**Timeline**: Phases 3-6 (2 weeks), Phases 7-9 (2 weeks), Phases 10-11 (1 week)

---

## Next: PHASE 2 BOT REMOVAL

After Phase 1 audit, begin Phase 2: Remove all bot spawning per BOT_REMOVAL_PLAN.md
