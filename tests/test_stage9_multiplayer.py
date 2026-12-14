import asyncio
import argparse
import json
import math
import sys
import time
import requests
import websockets
import traceback
from pathlib import Path

# Color print utilities
def print_header(title: str):
    print("\n" + "=" * 70)
    print(f" 🧪 {title}")
    print("=" * 70)

def print_pass(msg: str):
    print(f"  [PASS] {msg}")

def print_fail(msg: str):
    print(f"  [FAIL] {msg}")

async def run_stage9_suite(base_url: str):
    ws_base = base_url.replace("http://", "ws://").replace("https://", "wss://")
    print_header("STAGE 9: MULTIPLAYER GAME SERVER & AUTHORITATIVE CONNECTIVITY")
    print(f"Target Server URL: {base_url}")
    print(f"Target WebSocket : {ws_base}")

    # TEST 1: Backend Health
    print("\n--- Test 1: Backend Health Check ---")
    try:
        r = requests.get(f"{base_url}/api/health", timeout=5)
        assert r.status_code == 200, f"Expected 200, got {r.status_code}"
        data = r.json()
        assert data.get("status") == "ok", f"Expected status 'ok', got {data.get('status')}"
        print_pass(f"Backend is healthy: {data.get('app_name')} v{data.get('version')} (uptime: {data.get('uptime_seconds')}s)")
    except Exception as e:
        print_fail(f"Health check failed: {e}")
        return False

    # TEST 2 & 3: Room Creation, WebSocket Connection & Client Registration
    print("\n--- Test 2 & 3: Room Creation, WebSocket Connection & Registration ---")
    room_id = f"TEST{int(time.time()) % 10000:04d}"
    try:
        # Create room via REST
        r = requests.post(f"{base_url}/api/game/rooms", json={"room_id": room_id, "name": "Stage9 Test Arena"}, timeout=5)
        assert r.status_code == 200, f"Room creation returned {r.status_code}"
        print_pass(f"Created test room: {room_id}")

        # Connect WebSocket
        ws_url = f"{ws_base}/ws/game/{room_id}"
        async with websockets.connect(ws_url) as ws:
            # Send join handshake
            join_msg = {
                "type": "join",
                "player_id": "test_player_1",
                "name": "Alpha Commander",
                "is_human": True,
                "client_type": "android"
            }
            await ws.send(json.dumps(join_msg))

            # Receive welcome
            welcome_raw = await asyncio.wait_for(ws.recv(), timeout=3.0)
            welcome = json.loads(welcome_raw)
            assert welcome.get("type") == "welcome", f"Expected welcome, got {welcome}"
            assert welcome.get("player_id") == "test_player_1"
            assert welcome.get("is_host") is True, "First player should be elected host"
            print_pass(f"Registered player 'Alpha Commander' (Color: {welcome.get('color')}, Host: {welcome.get('is_host')})")
    except Exception as e:
        print_fail(f"WebSocket connection / registration failed: {e}")
        return False

    # TEST 4, 5 & 6: Input Submission, Authoritative Physics & State Broadcast
    print("\n--- Test 4, 5 & 6: Input Submission, Physics & State Broadcast ---")
    try:
        ws_url = f"{ws_base}/ws/game/{room_id}"
        async with websockets.connect(ws_url) as ws:
            await ws.send(json.dumps({"type": "join", "player_id": "physics_pilot", "name": "Physics Pilot", "is_human": True}))
            welcome = json.loads(await asyncio.wait_for(ws.recv(), timeout=3.0))
            
            # Wait for first state update to get initial position
            initial_state = None
            for _ in range(5):
                msg = json.loads(await asyncio.wait_for(ws.recv(), timeout=2.0))
                if msg.get("type") == "game_state":
                    initial_state = msg
                    break
            
            assert initial_state is not None, "Did not receive initial game_state"
            p_initial = next(p for p in initial_state["players"] if p["player_id"] == "physics_pilot")
            init_x, init_y = p_initial["x"], p_initial["y"]
            print_pass(f"Initial authoritative position: ({init_x}, {init_y})")

            # Submit input: move East (dx=1.0, dy=0.0)
            await ws.send(json.dumps({
                "type": "input",
                "dx": 1.0,
                "dy": 0.0,
                "angle": 90.0,
                "seq": 1,
                "client_time": time.time()
            }))
            print_pass("Submitted input: Move East (dx=1.0, dy=0.0)")

            # Wait for 300ms of physics ticks
            await asyncio.sleep(0.3)

            # Read latest state broadcast
            latest_state = None
            for _ in range(10):
                msg = json.loads(await asyncio.wait_for(ws.recv(), timeout=2.0))
                if msg.get("type") == "game_state":
                    latest_state = msg
                    break

            assert latest_state is not None, "Did not receive game_state after input"
            p_moved = next(p for p in latest_state["players"] if p["player_id"] == "physics_pilot")
            moved_x, moved_y = p_moved["x"], p_moved["y"]
            print_pass(f"Updated authoritative position: ({moved_x}, {moved_y})")

            # Verify position moved eastward authoritatively
            assert moved_x > init_x, f"Expected moved_x ({moved_x}) > init_x ({init_x})"
            print_pass("Server authoritatively calculated displacement and broadcasted state!")
    except Exception as e:
        print_fail(f"Physics / Broadcast test failed: {e}")
        traceback.print_exc()
        return False

    # TEST 7: Multiple Simultaneous Clients (At least 8 concurrent clients)
    print("\n--- Test 7: Multiple Simultaneous Clients (8 Concurrent Clients) ---")
    sim_room = f"SIM{int(time.time()) % 10000:04d}"
    requests.post(f"{base_url}/api/game/rooms", json={"room_id": sim_room, "name": "Load Test Arena"}, timeout=5)
    
    async def client_worker(client_idx: int):
        ws_url = f"{ws_base}/ws/game/{sim_room}"
        pid = f"player_{client_idx}"
        async with websockets.connect(ws_url) as ws:
            # Join
            await ws.send(json.dumps({
                "type": "join",
                "player_id": pid,
                "name": f"Trooper-{client_idx}",
                "is_human": (client_idx <= 3)  # First 3 human, rest bots to verify separation
            }))
            # Await welcome
            await asyncio.wait_for(ws.recv(), timeout=3.0)

            # Send movement inputs and ping
            for seq in range(5):
                angle = (client_idx * 45.0 + seq * 10.0) % 360.0
                rad = math.radians(angle)
                await ws.send(json.dumps({
                    "type": "input",
                    "dx": math.cos(rad),
                    "dy": math.sin(rad),
                    "angle": angle,
                    "seq": seq + 1,
                    "client_time": time.time()
                }))
                await ws.send(json.dumps({"type": "ping", "client_time": time.time()}))
                await asyncio.sleep(0.08)

            # Collect states to verify all 8 players appear in the room state
            states = []
            for _ in range(5):
                msg = json.loads(await asyncio.wait_for(ws.recv(), timeout=2.0))
                if msg.get("type") == "game_state":
                    states.append(msg)
            
            return len(states) > 0, states[-1]["player_count"] if states else 0

    try:
        t0 = time.time()
        results = await asyncio.gather(*(client_worker(i) for i in range(1, 9)))
        elapsed = time.time() - t0
        all_ok = all(r[0] for r in results)
        max_seen_players = max(r[1] for r in results)
        assert all_ok, "One or more client workers failed"
        assert max_seen_players >= 8, f"Expected 8 players in room state, saw {max_seen_players}"
        print_pass(f"8 simultaneous clients successfully connected, moved, and synchronized in {elapsed:.2f}s (seen players: {max_seen_players})")
    except Exception as e:
        print_fail(f"Simultaneous 8-client test failed: {e}")
        return False

    # TEST 8: Disconnect and Reconnect
    print("\n--- Test 8: Disconnect and Reconnect Handling ---")
    recon_room = f"REC{int(time.time()) % 10000:04d}"
    requests.post(f"{base_url}/api/game/rooms", json={"room_id": recon_room, "name": "Reconnection Arena"}, timeout=5)
    
    try:
        recon_pid = "recon_test_pilot"
        ws_url = f"{ws_base}/ws/game/{recon_room}"
        
        # Session 1: Connect and move
        async with websockets.connect(ws_url) as ws1:
            await ws1.send(json.dumps({"type": "join", "player_id": recon_pid, "name": "Recon Pilot", "is_human": True}))
            await ws1.recv()
            await ws1.send(json.dumps({"type": "input", "dx": 1.0, "dy": 1.0, "seq": 1}))
            await asyncio.sleep(0.2)
            # Socket closes here
        
        # Verify room state marks player disconnected
        room_data = requests.get(f"{base_url}/api/game/rooms/{recon_room}").json()
        p = next(p for p in room_data["players"] if p["player_id"] == recon_pid)
        assert p["connected"] is False, "Player should be marked disconnected after socket close"
        print_pass("Server detected unexpected disconnection and preserved player state")

        # Session 2: Reconnect with same player_id
        async with websockets.connect(ws_url) as ws2:
            await ws2.send(json.dumps({"type": "join", "player_id": recon_pid, "name": "Recon Pilot", "is_human": True}))
            recon_welcome = json.loads(await asyncio.wait_for(ws2.recv(), timeout=3.0))
            assert recon_welcome.get("player_id") == recon_pid
            
            # Check updated room state
            room_data2 = requests.get(f"{base_url}/api/game/rooms/{recon_room}").json()
            p2 = next(p for p in room_data2["players"] if p["player_id"] == recon_pid)
            assert p2["connected"] is True, "Player should be marked connected after reconnect"
            print_pass("Player successfully reconnected and resumed session seamlessly!")
    except Exception as e:
        print_fail(f"Disconnect/Reconnect test failed: {e}")
        return False

    # TEST 9: Malformed Input Handling
    print("\n--- Test 9: Malformed Input Handling ---")
    try:
        mal_room = f"MAL{int(time.time()) % 10000:04d}"
        requests.post(f"{base_url}/api/game/rooms", json={"room_id": mal_room}, timeout=5)
        ws_url = f"{ws_base}/ws/game/{mal_room}"
        
        async with websockets.connect(ws_url) as ws:
            await ws.send(json.dumps({"type": "join", "player_id": "mal_pilot", "name": "Hacker"}))
            await ws.recv()

            # 1. Send huge velocity magnitude (Speed hack attempt: dx=99999.0)
            await ws.send(json.dumps({"type": "input", "dx": 99999.0, "dy": 99999.0, "seq": 1}))
            await asyncio.sleep(0.15)
            
            # Read state
            msg = json.loads(await asyncio.wait_for(ws.recv(), timeout=2.0))
            if msg.get("type") == "game_state":
                p = next(p for p in msg["players"] if p["player_id"] == "mal_pilot")
                # Speed must be clamped to MAX_TANK_SPEED (200 px/s)
                speed = math.hypot(p["vx"], p["vy"])
                assert speed <= 201.0, f"Speed was not clamped! vx={p['vx']}, vy={p['vy']}"
                print_pass("Speed hack attempt authoritatively clamped to MAX_TANK_SPEED!")

            # 2. Send corrupt / invalid types
            await ws.send(json.dumps({"type": "input", "dx": "invalid_number", "dy": None}))
            await ws.send(json.dumps({"type": "unknown_junk_payload", "foo": "bar"}))
            await asyncio.sleep(0.1)

            # Server should still be alive and responding
            await ws.send(json.dumps({"type": "ping", "client_time": time.time()}))
            received_pong = False
            for _ in range(5):
                msg = json.loads(await asyncio.wait_for(ws.recv(), timeout=2.0))
                if msg.get("type") == "pong":
                    received_pong = True
                    break
            assert received_pong, "Did not receive pong response after malformed messages"
            print_pass("Server gracefully resisted malformed inputs without crashing and responded to ping!")
    except Exception as e:
        print_fail(f"Malformed input test failed: {e}")
        return False

    print("\n" + "=" * 70)
    print(" 🌟 ALL 9 MULTIPLAYER AND CONNECTIVITY TESTS PASSED SUCCESSFULLY! 🌟")
    print("=" * 70 + "\n")
    return True

def main():
    parser = argparse.ArgumentParser(description="CloudArena Stage 9 Automated Multiplayer Test Suite")
    parser.add_argument("--server", default="http://localhost:8080", help="Target CloudArena server URL")
    args = parser.parse_args()

    success = asyncio.run(run_stage9_suite(args.server))
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
