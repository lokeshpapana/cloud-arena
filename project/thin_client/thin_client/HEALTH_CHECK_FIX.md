# Cloud Arena Health Check Fix Guide

## Problem Summary

HTTP health checks fail when targeting Godot's WebSocket port (9000) because Godot's WebSocket implementation (RFC 6455 compliant) only accepts WebSocket upgrade requests. Raw HTTP GET returns:

```
Error: Missing or invalid header 'upgrade'. Expected value 'websocket'.
```

## Solution: Option 1 (Recommended - Smallest & Safest)

**No code changes required. Only configuration update.**

### Implementation Steps

#### Step 1: Update Health Check Configuration

**Before (incorrect):**
```bash
# Health check targets Godot directly
curl http://localhost:9000/health
# ✗ FAILS - Godot rejects raw HTTP
```

**After (correct):**
```bash
# Health check targets proxy instead
curl http://localhost:10000/health
# ✓ PASS - Proxy returns "OK - Cloud Arena Proxy"
```

#### Step 2: Document Port Responsibilities

Create `.kiro/docs/PORTS.md`:

```markdown
# Cloud Arena Port Reference

## Public Ports

| Port | Service | Protocol | Health Check |
|------|---------|----------|---|
| 10000 | Cloud Arena Proxy | HTTP + WebSocket | GET http://localhost:10000/health |

## Internal Ports (Development Only)

| Port | Service | Protocol | Notes |
|------|---------|----------|---|
| 9000 | Godot WebSocket Server | WebSocket (RFC 6455 only) | No HTTP endpoints |

## Important

- **Always** monitor the proxy port (10000), not Godot port (9000)
- Godot's WebSocket implementation is protocol-strict by design
- Raw HTTP connections to port 9000 will be rejected
```

#### Step 3: Update Docker Configuration (if applicable)

If using Docker health checks, update Dockerfile or docker-compose.yml:

```dockerfile
# Before (incorrect)
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD curl -f http://localhost:9000/health || exit 1

# After (correct)
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD curl -f http://localhost:10000/health || exit 1
```

#### Step 4: Update Monitoring/Alerting Scripts

If using Prometheus, Datadog, or similar:

```yaml
# prometheus.yml - Before (incorrect)
- targets: ['localhost:9000']
  labels:
    job: 'godot'

# prometheus.yml - After (correct)
- targets: ['localhost:10000']
  labels:
    job: 'cloud-arena-proxy'
```

#### Step 5: Add Documentation Comment

In your deployment or CI/CD scripts, add:

```bash
# Cloud Arena Health Check
# NOTE: Monitor proxy (10000), not Godot (9000)
# Godot's WebSocket server only accepts WebSocket upgrade requests per RFC 6455
# Raw HTTP checks on port 9000 will fail - this is expected behavior
curl -s http://localhost:10000/health | grep -q "OK" && echo "✓ Proxy healthy" || echo "✗ Proxy down"
```

---

## Verification

Run the integration test to verify the fix:

```bash
python integration_test_full.py
```

Expected output:
```
[PASS        ] Health check returns 200 OK
           → Response: OK - Cloud Arena Proxy
[PASS        ] Room registration successful
           → Code: 123456
[PASS        ] WebSocket upgrade through proxy
           → Received HTTP 101 Switching Protocols
```

---

## Why This Fix Is Safe

1. ✓ **Zero game code changes** - Complies with constraint
2. ✓ **Zero proxy code changes** - No risk of introducing bugs
3. ✓ **Correct architecture** - Health checks target entry point, not internal service
4. ✓ **Already working** - Proxy health endpoint is operational
5. ✓ **Reversible** - If needed, can be undone by reverting config files
6. ✓ **Industry standard** - Standard microservices pattern

---

## Why HTTP Health Check on Godot Fails (Technical Details)

When a raw HTTP GET request reaches Godot's WebSocket port:

1. Client sends: `GET / HTTP/1.1\r\nHost: localhost:9000\r\n\r\n`
2. Godot receives the request and checks for `Upgrade: websocket` header
3. Header is missing → Godot rejects the connection
4. Error logged: `Missing or invalid header 'upgrade'. Expected value 'websocket'.`
5. Connection closed without response

This is **correct behavior** per RFC 6455 (WebSocket Protocol):

> [RFC 6455 Section 1.3] To establish a WebSocket connection, a client sends a handshake request with:
> - HTTP/1.1 or higher
> - `Connection: Upgrade` header
> - `Upgrade: websocket` header

Godot strictly enforces this protocol requirement. Raw HTTP is not WebSocket, so it's rejected.

---

## Alternative Solutions (If Proxy Health Check Insufficient)

### Option 2: TCP Socket Health Check

If your monitoring tool requires checking Godot directly:

```python
import socket

def is_godot_reachable(host='127.0.0.1', port=9000):
    """Check if Godot port is listening (TCP only, no protocol parsing)"""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex((host, port))
    sock.close()
    return result == 0
```

**Pros:** Simple, zero code changes, confirms port is listening
**Cons:** Doesn't verify Godot process is responsive (just port availability)

### Option 3: WebSocket Health Check

Create a minimal WebSocket client to verify Godot responsiveness:

```python
def websocket_health_check(host='127.0.0.1', port=9000):
    """Verify Godot accepts WebSocket connections"""
    import socket, hashlib, base64
    
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.connect((host, port))
        key = "aGVhbHRoY2hlY2s="
        
        upgrade_req = (
            "GET / HTTP/1.1\r\n"
            "Host: localhost\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            "Sec-WebSocket-Version: 13\r\n"
            "\r\n"
        )
        sock.sendall(upgrade_req.encode())
        
        response = sock.recv(1024)
        return b"101" in response  # 101 Switching Protocols
    except:
        return False
    finally:
        sock.close()
```

**Pros:** True verification of Godot responsiveness
**Cons:** More complex, still doesn't replace monitoring proxy

---

## Summary

| Aspect | Option 1 (Recommended) | Option 2 | Option 3 |
|--------|-------|----------|----------|
| Code Changes | None | None | Minimal |
| Configuration Changes | Yes (update health check target) | Yes | Yes |
| Complexity | Lowest | Low | Medium |
| Maintenance | Lowest | Low | Medium |
| Safety | Highest | High | High |
| Effectiveness | ✓ Full | Partial | Full |
| Time to Implement | < 5 minutes | < 10 minutes | < 30 minutes |

**Recommendation:** Implement Option 1 immediately (update health check target from port 9000 to 10000).

If additional verification needed later, add Option 2 or 3 as secondary checks.
