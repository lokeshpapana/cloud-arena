#!/bin/bash
# Start proxy server and Godot game server
# Render.com sets PORT environment variable (default 10000)

set -e  # Exit on first error

echo "[STARTUP] ========================================"
echo "[STARTUP] Cloud Arena - Starting Servers"
echo "[STARTUP] ========================================"

# Configuration
PUBLIC_PORT=${PORT:-10000}           # Render sets this
GODOT_INTERNAL_PORT=10001            # Internal only
STARTUP_TIMEOUT=10

# Validate environment
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] python3 not found"
    exit 1
fi

if ! command -v godot &> /dev/null; then
    echo "[ERROR] godot not found"
    exit 1
fi

echo "[STARTUP] Configuration:"
echo "[STARTUP]   PUBLIC_PORT (proxy): $PUBLIC_PORT"
echo "[STARTUP]   GODOT_INTERNAL_PORT: $GODOT_INTERNAL_PORT"

# Clean up stale processes (if any)
pkill -f "python3.*proxy_server" || true
sleep 1

# Start proxy server on public port
echo "[STARTUP] Starting proxy server..."
export GODOT_PORT=$GODOT_INTERNAL_PORT  # CRITICAL: Tell proxy where Godot is
PORT=$PUBLIC_PORT python3 /app/proxy_server.py &
PROXY_PID=$!
echo "[STARTUP] Proxy started (PID: $PROXY_PID)"

# Wait for proxy to start
sleep 2

# Start Godot game server on internal port
echo "[STARTUP] Starting Godot server..."
PORT=$GODOT_INTERNAL_PORT /usr/local/bin/godot --headless --path /app/godot &
GODOT_PID=$!
echo "[STARTUP] Godot started (PID: $GODOT_PID)"

# Wait for Godot to start
sleep 3

# Validate services are listening
echo "[STARTUP] Validating services..."
VALIDATED=0

# Check proxy
if nc -z 127.0.0.1 $PUBLIC_PORT 2>/dev/null; then
    echo "[STARTUP] ✓ Proxy listening on 127.0.0.1:$PUBLIC_PORT"
    VALIDATED=$((VALIDATED + 1))
else
    echo "[ERROR] ✗ Proxy NOT listening on 127.0.0.1:$PUBLIC_PORT"
fi

# Check Godot
if nc -z 127.0.0.1 $GODOT_INTERNAL_PORT 2>/dev/null; then
    echo "[STARTUP] ✓ Godot listening on 127.0.0.1:$GODOT_INTERNAL_PORT"
    VALIDATED=$((VALIDATED + 1))
else
    echo "[ERROR] ✗ Godot NOT listening on 127.0.0.1:$GODOT_INTERNAL_PORT"
fi

if [ $VALIDATED -ne 2 ]; then
    echo "[ERROR] Services failed to start correctly"
    kill $PROXY_PID $GODOT_PID 2>/dev/null || true
    exit 1
fi

echo "[STARTUP] ========================================"
echo "[STARTUP] All servers started successfully!"
echo "[STARTUP] ========================================"
echo "[STARTUP] Architecture:"
echo "[STARTUP]   Client → https://your-app.onrender.com:443 (public)"
echo "[STARTUP]   Render routes 443 → 127.0.0.1:$PUBLIC_PORT (proxy)"
echo "[STARTUP]   Proxy routes WebSocket → 127.0.0.1:$GODOT_INTERNAL_PORT (Godot)"
echo "[STARTUP] Registry:"
echo "[STARTUP]   Room registration: POST /registry/rooms/register"
echo "[STARTUP]   Room lookup: GET /registry/rooms/{code}"
echo "[STARTUP] Health check:"
echo "[STARTUP]   Endpoint: http://localhost:$PUBLIC_PORT/"
echo "[STARTUP]   Response: 200 OK from proxy"
echo "[STARTUP] ========================================"

# Handle shutdown gracefully
trap "echo '[SHUTDOWN] Terminating services...'; kill $PROXY_PID $GODOT_PID 2>/dev/null || true" SIGTERM SIGINT

# Wait for both services (blocks forever unless interrupted)
wait $PROXY_PID $GODOT_PID