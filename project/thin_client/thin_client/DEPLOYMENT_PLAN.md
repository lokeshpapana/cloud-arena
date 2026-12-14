# Deployment Plan - Infrastructure & Operations

**Objective**: Deploy Cloud Arena game server to production cloud hosting and clients to Windows/Android platforms.

**Current Status**: Framework in place; deployment not yet tested at production scale.

---

## 1. ARCHITECTURE OVERVIEW

```
┌─────────────────────────────────────────────────────┐
│                   INTERNET                          │
└──────────────┬──────────────────────────────────────┘
               │
         ┌─────┴─────┐
         │  Registry │ (Vercel Function)
         │  API      │ POST /rooms/register
         └─────┬─────┘ GET /rooms/{code}
               │
         ┌─────┴──────────────────────┐
         │   Cloud Game Server        │
         │   (Render.com or VPS)      │
         │   - WebSocket on :10001    │
         │   - Room management        │
         │   - Physics simulation     │
         │   - Damage validation      │
         └─────┬──────────────────────┘
               │
      ┌────────┼────────┐
      │        │        │
   ┌──┴──┐  ┌──┴──┐  ┌──┴──┐
   │PC 1 │  │PC 2 │  │APK  │
   │     │  │     │  │Mobile
   └─────┘  └─────┘  └─────┘
```

---

## 2. SERVER HOSTING OPTIONS

### Option A: Render.com (Recommended for Getting Started)
**Pros**:
- Free tier: 750 hours/month (unlimited concurrent matches)
- Automatic deployment from GitHub
- SSL/HTTPS included
- Simple environment variables
- Auto-restart on crash

**Cons**:
- Sleeps after 15 minutes (cold start = ~60 seconds)
- 5 GB bandwidth/month limit
- Limited to free tier resources

**Cost**: Free (tier 1)

**Setup**:
1. Connect GitHub repo to Render
2. Create web service from `render.yaml` blueprint
3. Set environment variables:
   ```
   GODOT_PORT=10001
   GODOT_ENVIRONMENT=production
   REGISTRY_URL=https://[registry-service].onrender.com/
   ```
4. Deploy

**Deployment time**: ~2 minutes

### Option B: VPS (DigitalOcean, Linode, AWS Lightsail)
**Pros**:
- Full control
- Always-on (no cold start)
- Scalable resources
- Geographic distribution possible

**Cons**:
- More complex setup
- Monthly cost ($5-20)
- Manual deployment
- TLS certificates (Let's Encrypt required)

**Cost**: $5-20/month

**Setup**:
1. Provision Ubuntu 22.04 VPS
2. Install Docker: `apt-get install docker.io`
3. Clone repo, build image: `docker build -t cloud-arena .`
4. Run: `docker run -e GODOT_PORT=10001 -p 10001:10001 cloud-arena`
5. Configure TLS with Caddy or Nginx

### Option C: Local PC (Development Only)
**Pros**:
- Zero cost
- Full control
- Fast iteration

**Cons**:
- Not internet-accessible
- Requires static IP or port forwarding
- Closes when PC shuts down
- NAT issues

**Setup**:
```bash
cd godot
godot --headless --path . &
```

**Recommendation**: Use Render.com for production MVP, migrate to VPS if scaling needed.

---

## 3. GAME SERVER DEPLOYMENT

### 3.1 Dockerfile Configuration
**Location**: `godot/Dockerfile`

**Current**:
```dockerfile
FROM ubuntu:22.04
RUN apt-get install -y godot-4.7-stable wget unzip
RUN wget https://github.com/godotengine/godot/releases/download/4.7-stable/Godot_v4.7-stable_linux.x86_64.zip
# ... etc ...
EXPOSE ${PORT}
CMD ["/app/start_servers.sh"]
```

**Verification**:
- [ ] Uses Godot 4.7-stable
- [ ] Installs Python 3 for proxy server
- [ ] Copies project files (`godot/`, `proxy_server.py`, `start_servers.sh`)
- [ ] Exposes port (dynamic from $PORT or $GODOT_PORT)
- [ ] Health check configured

**Build test**:
```bash
docker build -t cloud-arena .
docker run -e GODOT_PORT=10001 -p 10001:10001 cloud-arena
# Should print: "[STARTUP] Cloud Arena - Starting Servers"
```

### 3.2 Server Startup Script
**Location**: `godot/start_servers.sh`

**Current behavior**:
1. Start proxy server on $PORT (public)
2. Start Godot on internal port 10001
3. Validate both listening
4. Trap SIGTERM for graceful shutdown

**Verification**:
```bash
bash start_servers.sh
# Should print:
# [STARTUP] Proxy listening on 127.0.0.1:10000
# [STARTUP] Godot listening on 127.0.0.1:10001
# [STARTUP] All servers started successfully!
```

### 3.3 Godot Server Mode
**Configuration** (in `ServerConfig.gd`):
```gdscript
var is_headless = DisplayServer.get_name() == "headless"

func _ready() -> void:
    if is_headless:
        _start_server_mode()
        return
    # ... normal client initialization ...

func _start_server_mode() -> void:
    print("[Server] Starting in headless mode")
    
    var port = int(OS.get_environment("GODOT_PORT") or "10001")
    if not net.host(port):
        get_tree().quit()
        return
    
    print("[Server] Listening on port %d" % port)
    # Wait for clients
```

### 3.4 Health Check Endpoint
**Requirement**: Render/cloud provider pings HTTP GET `/` every 30s

**Current**: NetTransport returns 200 OK on `/` (but Godot doesn't expose HTTP)

**Solution**: Proxy server responds to health checks

**Proxy implementation**:
```python
# proxy_server.py: add HTTP handler
if path == "/" or path == "/health":
    response = "OK - Cloud Arena Server"
    self.send_response(200)
    self.send_header("Content-Type", "text/plain")
    self.end_headers()
    self.wfile.write(response.encode())
    return
```

---

## 4. CLIENT DEPLOYMENT

### 4.1 Windows PC Build

**Export preset**:
```
Platform: Windows Desktop
Target Path: dist/cloud_arena_windows.exe
Features: GL Compatibility
```

**Build command**:
```bash
godot --export "Windows Desktop" dist/cloud_arena_windows.exe
```

**Deliverable**: `cloud_arena_windows.exe` (~150 MB)

**Installation**:
1. Download EXE
2. Double-click to run
3. First run: prompts for server URL (dev/prod)

### 4.2 Android APK Build

**Prerequisites**:
- [ ] Android SDK installed
- [ ] Android NDK version compatible with Godot 4.7
- [ ] Keystore signed

**Export preset** (`godot/export_presets.cfg`):
```
[preset.1]
name="Android"
platform="Android"
export_path="dist/cloud_arena.apk"
```

**Build command**:
```bash
godot --export "Android" dist/cloud_arena.apk
```

**Deliverable**: `cloud_arena.apk` (~120 MB)

**Installation**:
1. Download APK
2. Enable "Unknown Sources" in Android settings
3. Open APK, install
4. Launch app

### 4.3 Configuration Management

**Development**:
```
Server: localhost:10001
Registry: http://localhost:8080/
Environment: dev
```

**Production**:
```
Server: cloud-arena-server.onrender.com:443
Registry: https://[registry-service].onrender.com/
Environment: prod
```

**How set**:
- **Environment variable**: `GODOT_ENVIRONMENT=dev|prod`
- **ServerConfig.gd** reads and applies
- **Player can override** in settings menu

---

## 5. REGISTRY & ROOM DISCOVERY

### 5.1 Registry API (Vercel Function)

**Endpoints**:
```
POST /api/rooms/register
  Input: {code, host, port, host_name, max_players, current_players}
  Output: {ok: bool, code: str}

GET /api/rooms/{code}
  Output: {ok: bool, host, port, ...}

GET /api/rooms
  Output: {ok: bool, rooms: [{code, host_name, players, ...}]}

POST /api/rooms/{code}/heartbeat
  Input: {current_players}
  Output: {ok: bool}

POST /api/rooms/{code}/unregister
  Output: {ok: bool}
```

**Implementation**:
```javascript
// vercel/api/rooms/register.js
export default async (req, res) => {
  if (req.method === 'POST') {
    const { code, host, port, host_name } = req.body;
    // Store in database or in-memory
    rooms[code] = {code, host, port, host_name, 
                   registered_at: Date.now()};
    res.json({ ok: true, code });
  }
};

// vercel/api/rooms/[code].js
export default async (req, res) => {
  const { code } = req.query;
  const room = rooms[code];
  if (!room) {
    res.status(404).json({ ok: false, error: "Not found" });
  } else {
    res.json({ ok: true, ...room });
  }
};
```

### 5.2 Room Expiry
Rooms auto-remove after 10 minutes without heartbeat (no players actively using server).

**Server-side heartbeat** (GameRoot.gd):
```gdscript
func _process(dt):
    heartbeat_timer += dt
    if heartbeat_timer > 30.0:  # Every 30 seconds
        heartbeat_timer = 0.0
        room_registry.send_heartbeat(room_mgr.human_count(room))
```

---

## 6. TESTING CHECKLIST

### Pre-Deployment
- [ ] Local server runs: `godot --headless --path . &`
- [ ] Server listens on port 10001
- [ ] Two local clients connect and play match
- [ ] No crashes or memory leaks over 30-minute test

### Docker Build
- [ ] `docker build -t cloud-arena .` succeeds
- [ ] `docker run -p 10001:10001 cloud-arena` starts
- [ ] Server listens inside container on 10001
- [ ] External client can connect to localhost:10001

### Render Deployment
- [ ] Repository connected to Render
- [ ] `render.yaml` blueprint applies
- [ ] Service deploys successfully
- [ ] Health checks pass
- [ ] WebSocket connection from client works

### Real Network Test
- [ ] PC 1: Run Windows client
- [ ] PC 2: Run Windows client
- [ ] Both lookup room on cloud registry
- [ ] Both connect to cloud server
- [ ] Both spawn and play match
- [ ] Latency acceptable (<100ms)
- [ ] No disconnects during 10-minute test

### Cross-Platform Test
- [ ] PC runs Windows client
- [ ] Android runs APK
- [ ] Both join same room code
- [ ] Both play match together

---

## 7. OPERATIONS & MONITORING

### 7.1 Server Logs
**Location**: 
- Render: Dashboard → Logs
- VPS: `/var/log/cloud-arena.log`

**Key metrics to monitor**:
- Port 10001 listening
- Clients connecting
- Matches starting/ending
- Crashes or errors

**Expected output**:
```
[NetTransport] Hosting on 0.0.0.0:10001
[NetTransport] Peer 2 connected
[GameRoot] Room 123456 created
[GameRoot] Player "Alice" (cid=1) joined
[GameRoot] Match starting...
[GameRoot] Player "Bob" died to "Alice"
[GameRoot] Match ended
```

### 7.2 Metrics Collection
**MonitorLink** posts to monitoring API:
```
POST /api/events
  {type: "MATCH_STARTED", room_code, player_count, ...}

POST /api/metrics
  {latency_ms, loss_pct, bandwidth_kbps, ...}
```

**Dashboard** (optional): Visualize matches, players, performance

### 7.3 Alerting (Optional)
If server crashes:
- Email to admin
- Automatic restart (Render/systemd)
- PagerDuty integration (production)

---

## 8. SCALING CONSIDERATIONS

### Current Limits
- **8 players per match** (architecture limit)
- **1 match per server instance** (practical for free tier)
- **Concurrent players**: 8 (Render free tier)

### Scaling Up
**Multiple rooms**:
- Run multiple server instances
- Load balancer (AWS ELB, Render multiple services)
- Registry distributes to different server IPs

**Geographic distribution**:
- Server in US, EU, Asia-Pacific regions
- Clients connect to nearest region

**Example**:
```
Render Services:
  - cloud-arena-us.onrender.com (port 10001)
  - cloud-arena-eu.onrender.com (port 10001)
  - cloud-arena-ap.onrender.com (port 10001)

Client latency based:
  < 50ms US → us.onrender.com
  < 50ms EU → eu.onrender.com
  < 50ms AP → ap.onrender.com
```

---

## 9. TROUBLESHOOTING

### Server won't start
**Logs**:
```
[ERROR] Failed to bind port 10001
```
**Cause**: Port already in use or permission denied  
**Fix**: Check `netstat -tulpn | grep 10001`; kill process or use different port

### Clients can't connect
**Error**: "Connection refused"  
**Cause**: Server not listening or firewall blocking  
**Fix**: 
1. Verify server started: `telnet localhost 10001`
2. Allow port in firewall: `ufw allow 10001`

### Registry lookup fails
**Error**: "Room not found"  
**Cause**: Registry API unreachable or wrong URL  
**Fix**:
1. Verify registry is running
2. Verify URL in ServerConfig matches actual endpoint

### High latency / lag
**Symptom**: Delayed movement, desync  
**Cause**: Network congestion or far from server  
**Mitigation**: 
1. Run server in nearest region
2. Reduce snapshot rate (NET_TICK)
3. Enable bandwidth limiting

---

## 10. DEPLOYMENT TIMELINE

| Phase | Task | Duration | Owner |
|-------|------|----------|-------|
| 1 | Local server testing | 2h | Dev |
| 2 | Docker build & test | 1h | DevOps |
| 3 | Render.com setup | 30min | DevOps |
| 4 | Deploy to Render | 5min | DevOps |
| 5 | Real network test | 2h | QA |
| 6 | Windows client build | 1h | Dev |
| 7 | Android APK build | 1h | Dev |
| 8 | Cross-platform test | 2h | QA |
| 9 | Performance profiling | 2h | Perf |
| 10 | Stability test (8h) | 8h | QA |
| **Total** | | **~20h** | |

---

## 11. PRODUCTION READINESS CHECKLIST

### Infrastructure
- [ ] Server deployed and responding
- [ ] Health checks passing
- [ ] Registry API working
- [ ] TLS/HTTPS configured

### Client Builds
- [ ] Windows EXE builds and runs
- [ ] Android APK builds and installs
- [ ] Both can reach production server
- [ ] Configuration correct (prod URLs)

### Functionality
- [ ] 2-player match works
- [ ] 4v4 match works
- [ ] Cross-platform works
- [ ] No bots spawned
- [ ] Scores persist correctly

### Performance
- [ ] <100ms latency observable
- [ ] <1% packet loss
- [ ] Server CPU <50% at 8 players
- [ ] Bandwidth <500Kbps per client

### Stability
- [ ] 1-hour match without disconnects
- [ ] No memory leaks
- [ ] Server restart graceful
- [ ] Logs clear and useful

**When all checked**: Production ready ✓

---

## Next Steps

1. **Phase 2 (Bot Removal)**: Remove all bot spawning
2. **Phase 3-4**: Verify local server + 2 clients work
3. **Phase 7**: Deploy to Render.com and test real network
4. **Phase 10-11**: Stability testing and optimization

---

## Support & Contact

**Server issues**: Check logs, verify port, check firewall  
**Client issues**: Check ServerConfig, verify network connectivity  
**Registry issues**: Verify URL and DNS  
**Performance issues**: Check latency, enable link conditioning for testing
