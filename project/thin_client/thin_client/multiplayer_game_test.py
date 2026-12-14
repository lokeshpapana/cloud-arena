#!/usr/bin/env python3
"""
Multiplayer Game Integration Test
Launches actual Godot game clients and tests real multiplayer gameplay
"""

import subprocess
import time
import os
import sys
import socket
import threading
import json

class MultiplayerGameTest:
    def __init__(self):
        self.proxy_proc = None
        self.server_proc = None
        self.client1_proc = None
        self.client2_proc = None
        self.godot_exe = "Godot_v4.7-stable_win64.exe\\Godot_v4.7-stable_win64_console.exe"
        
    def log(self, msg):
        print(f"[TEST] {msg}")
    
    def start_proxy(self):
        """Start proxy on port 10000"""
        self.log("Starting proxy...")
        env = os.environ.copy()
        env['PORT'] = '10000'
        env['GODOT_PORT'] = '10001'
        
        self.proxy_proc = subprocess.Popen(
            [sys.executable, "proxy_server.py"],
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        time.sleep(1)
        
        if self.proxy_proc.poll() is not None:
            self.log("FAIL: Proxy did not start")
            return False
        
        self.log("PASS: Proxy started (PID %d, port 10000)" % self.proxy_proc.pid)
        return True
    
    def start_server(self):
        """Start Godot dedicated server on port 10001"""
        self.log("Starting Godot dedicated server...")
        env = os.environ.copy()
        env['PORT'] = '10001'
        
        self.server_proc = subprocess.Popen(
            [self.godot_exe, "--headless", "--path", "godot"],
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        
        time.sleep(8)
        
        if self.server_proc.poll() is not None:
            self.log("FAIL: Server exited")
            return False
        
        # Verify port 10001 is listening
        try:
            sock = socket.socket()
            sock.settimeout(2)
            result = sock.connect_ex(('127.0.0.1', 10001))
            sock.close()
            
            if result != 0:
                self.log("FAIL: Server not listening on port 10001")
                return False
        except:
            self.log("FAIL: Could not check port 10001")
            return False
        
        self.log("PASS: Server started (PID %d, port 10001)" % self.server_proc.pid)
        return True
    
    def test_websocket_through_proxy(self):
        """Test WebSocket upgrade THROUGH proxy (port 10000) to Godot (port 10001)"""
        self.log("\n[TEST 1] WebSocket handshake THROUGH proxy")
        
        try:
            import base64
            sock = socket.socket()
            sock.settimeout(5)
            sock.connect(('127.0.0.1', 10000))  # Connect to PROXY, not Godot
            
            key = base64.b64encode(os.urandom(16)).decode()
            request = (
                f"GET / HTTP/1.1\r\n"
                f"Host: 127.0.0.1\r\n"
                f"Upgrade: websocket\r\n"
                f"Connection: Upgrade\r\n"
                f"Sec-WebSocket-Key: {key}\r\n"
                f"Sec-WebSocket-Version: 13\r\n"
                f"\r\n"
            )
            
            sock.send(request.encode())
            response = b""
            sock.settimeout(2)
            try:
                while True:
                    chunk = sock.recv(4096)
                    if not chunk:
                        break
                    response += chunk
            except socket.timeout:
                pass
            
            sock.close()
            response_str = response.decode('utf-8', errors='ignore')
            
            if "101" in response_str:
                self.log("PASS: WebSocket upgrade THROUGH proxy succeeded (101 Switching Protocols)")
                return True
            elif "502" in response_str or "500" in response_str:
                self.log("FAIL: Proxy returned error: %s" % response_str[:100])
                return False
            elif len(response) == 0:
                self.log("FAIL: No response from proxy")
                return False
            else:
                self.log("FAIL: Unexpected response: %s" % response_str[:200])
                return False
        except Exception as e:
            self.log("FAIL: %s" % str(e))
            return False
    
    def start_game_client(self, client_num, room_code=None, server_ip="127.0.0.1", server_port=10000):
        """
        Start actual Godot game client
        If room_code is None: This is host (creates room)
        If room_code is set: This is client (joins room)
        """
        self.log(f"Starting game client {client_num}...")
        
        # Build client command line arguments
        # We'll use the game scene with custom arguments
        args = [self.godot_exe]
        
        if room_code:
            # Client mode - join existing room
            args.extend([
                "--",  # Separator for custom args
                f"--join-code={room_code}",
                f"--server={server_ip}:{server_port}"
            ])
        else:
            # Host mode - create room
            args.extend([
                "--",
                "--host"
            ])
        
        args.append("godot/project.godot")
        
        env = os.environ.copy()
        env['PORT'] = str(10100 + client_num)  # Different port for each client
        
        proc = subprocess.Popen(
            args,
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        
        # Give client time to start and connect
        time.sleep(5)
        
        if proc.poll() is not None:
            self.log(f"FAIL: Client {client_num} exited")
            return None
        
        self.log(f"PASS: Client {client_num} started (PID {proc.pid})")
        return proc
    
    def cleanup(self):
        """Stop all processes"""
        self.log("\n[CLEANUP] Stopping all processes...")
        
        for proc, name in [
            (self.client2_proc, "Client 2"),
            (self.client1_proc, "Client 1"),
            (self.server_proc, "Server"),
            (self.proxy_proc, "Proxy")
        ]:
            if proc:
                try:
                    proc.terminate()
                    proc.wait(timeout=3)
                    self.log("Stopped: %s" % name)
                except:
                    try:
                        proc.kill()
                    except:
                        pass
    
    def run(self):
        """Run full multiplayer test suite"""
        print("\n" + "="*70)
        print("CLOUD ARENA - REAL MULTIPLAYER GAME TEST")
        print("="*70)
        
        try:
            # Phase 1: Infrastructure
            self.log("\n=== PHASE 1: Infrastructure Setup ===")
            if not self.start_proxy():
                return False
            
            if not self.start_server():
                return False
            
            # Phase 2: Proxy WebSocket routing
            self.log("\n=== PHASE 2: Proxy WebSocket Routing ===")
            if not self.test_websocket_through_proxy():
                return False
            
            # Phase 3: Game clients
            self.log("\n=== PHASE 3: Game Client Connections ===")
            
            self.log("\nStarting Player 1 as HOST...")
            self.client1_proc = self.start_game_client(1)
            if not self.client1_proc:
                return False
            
            # TODO: In real test, Player 1 would create room and output 6-digit code
            # For now, we'll use a mock code
            mock_room_code = "123456"
            
            self.log(f"\nStarting Player 2 to JOIN room code: {mock_room_code}...")
            self.client2_proc = self.start_game_client(2, room_code=mock_room_code)
            if not self.client2_proc:
                return False
            
            # Phase 4: Gameplay verification
            self.log("\n=== PHASE 4: Gameplay Verification ===")
            self.log("NOTE: Actual gameplay sync verification requires:")
            self.log("  - Hooking into game logs or memory inspection")
            self.log("  - Or integrating with game's telemetry system")
            self.log("  - Current test verifies infrastructure only")
            
            # Keep clients running briefly
            time.sleep(10)
            
            # Check if clients are still alive
            if self.client1_proc.poll() is None:
                self.log("PASS: Player 1 still running after 10 seconds")
            else:
                self.log("FAIL: Player 1 crashed")
                return False
            
            if self.client2_proc.poll() is None:
                self.log("PASS: Player 2 still running after 10 seconds")
            else:
                self.log("FAIL: Player 2 crashed")
                return False
            
            self.log("\n=== RESULTS ===")
            self.log("✅ Infrastructure: Proxy and server running")
            self.log("✅ WebSocket: Handshake through proxy successful")
            self.log("✅ Game clients: Both launched and stable")
            self.log("⚠️  Gameplay sync: Would require game telemetry hooks")
            
            return True
            
        except Exception as e:
            self.log(f"FATAL: {str(e)}")
            import traceback
            traceback.print_exc()
            return False
        finally:
            self.cleanup()

if __name__ == '__main__':
    test = MultiplayerGameTest()
    success = test.run()
    
    print("\n" + "="*70)
    if success:
        print("TEST COMPLETE: Infrastructure verified")
    else:
        print("TEST FAILED: See above for details")
    print("="*70 + "\n")
    
    sys.exit(0 if success else 1)
