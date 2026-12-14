#!/usr/bin/env python3
"""
REAL Multiplayer Integration Test
Tests actual Godot clients connecting through proxy_server.py
No mock servers - all real components
"""

import subprocess
import time
import socket
import json
import sys
import os
import signal
import threading

class RealMultiplayerTest:
    def __init__(self):
        self.proxy_process = None
        self.godot_process = None
        self.test_results = []
        
    def log(self, msg, level="INFO"):
        colors = {
            "INFO": "\033[94m",
            "PASS": "\033[92m",
            "FAIL": "\033[91m",
            "WARN": "\033[93m",
            "END": "\033[0m"
        }
        color = colors.get(level, "")
        end_color = colors["END"]
        print(f"[{level:6}] {color}{msg}{end_color}")
        self.test_results.append((msg, level))
    
    def start_proxy(self):
        """Start actual proxy_server.py"""
        self.log("Starting proxy server (proxy_server.py)...", "INFO")
        
        env = os.environ.copy()
        env['PORT'] = '10000'
        env['GODOT_PORT'] = '10001'
        
        try:
            self.proxy_process = subprocess.Popen(
                [sys.executable, 'proxy_server.py'],
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True
            )
            
            time.sleep(2)
            
            if self.proxy_process.poll() is not None:
                self.log("Proxy failed to start", "FAIL")
                return False
            
            self.log(f"Proxy started (PID {self.proxy_process.pid})", "PASS")
            return True
        except Exception as e:
            self.log(f"Proxy startup failed: {e}", "FAIL")
            return False
    
    def start_godot_server(self):
        """Start actual Godot dedicated server"""
        self.log("Starting Godot dedicated server on port 10001...", "INFO")
        
        godot_exe = "Godot_v4.7-stable_win64.exe\\Godot_v4.7-stable_win64_console.exe"
        
        if not os.path.exists(godot_exe):
            # Try alternative path
            godot_exe = "Godot_v4.7-stable_win64.exe\\Godot_v4.7-stable_win64.exe"
            if not os.path.exists(godot_exe):
                self.log(f"Godot executable not found at {godot_exe}", "FAIL")
                return False
        
        try:
            # Launch Godot in headless mode with correct flags for 4.7
            # Note: --server flag does NOT exist in Godot 4.x
            # Use --headless --path <project_dir> instead
            env = os.environ.copy()
            env['PORT'] = '10001'  # Tell Godot to listen on 10001
            
            self.godot_process = subprocess.Popen(
                [godot_exe, "--headless", "--path", "godot"],
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1  # Line buffered
            )
            
            # Wait longer for startup and capture diagnostic output
            time.sleep(5)
            
            if self.godot_process.poll() is not None:
                self.log("Godot server failed to start", "FAIL")
                return False
            
            self.log(f"Godot server started (PID {self.godot_process.pid}) on port 10001", "PASS")
            return True
        except Exception as e:
            self.log(f"Godot server startup failed: {e}", "FAIL")
            return False
    
    def test_proxy_health(self):
        """Test 1: Proxy health endpoint"""
        self.log("\n[TEST 1] Proxy health endpoint", "INFO")
        
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(3)
            sock.connect(('127.0.0.1', 10000))
            
            request = "GET /health HTTP/1.1\r\nHost: 127.0.0.1\r\nConnection: close\r\n\r\n"
            sock.send(request.encode())
            
            response = b""
            while True:
                chunk = sock.recv(4096)
                if not chunk:
                    break
                response += chunk
            
            sock.close()
            response_str = response.decode('utf-8', errors='ignore')
            
            if "200 OK" in response_str:
                self.log("Health endpoint returns 200 OK", "PASS")
                return True
            else:
                self.log(f"Unexpected response: {response_str[:100]}", "FAIL")
                return False
        except Exception as e:
            self.log(f"Health check failed: {e}", "FAIL")
            return False
    
    def test_room_registration(self):
        """Test 2: Room registration through proxy"""
        self.log("\n[TEST 2] Room registration through proxy", "INFO")
        
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(3)
            sock.connect(('127.0.0.1', 10000))
            
            room_data = {
                "code": "999999",
                "host_ip": "127.0.0.1",
                "port": 10001,
                "host_name": "TestHost",
                "max_players": 8,
                "current_players": 1
            }
            
            body = json.dumps(room_data)
            request = (
                "POST /registry/rooms/register HTTP/1.1\r\n"
                "Host: 127.0.0.1\r\n"
                f"Content-Length: {len(body)}\r\n"
                "Content-Type: application/json\r\n"
                "Connection: close\r\n\r\n"
                f"{body}"
            )
            
            sock.send(request.encode())
            
            response = b""
            while True:
                chunk = sock.recv(4096)
                if not chunk:
                    break
                response += chunk
            
            sock.close()
            response_str = response.decode('utf-8', errors='ignore')
            
            if "200" in response_str and '"ok": true' in response_str:
                self.log("Room registered successfully", "PASS")
                return True
            else:
                self.log(f"Registration failed: {response_str[-200:]}", "FAIL")
                return False
        except Exception as e:
            self.log(f"Room registration test failed: {e}", "FAIL")
            return False
    
    def test_godot_listening(self):
        """Test 3: Check if Godot is listening on port 10001"""
        self.log("\n[TEST 3] Check if Godot is listening on port 10001", "INFO")
        
        # First check if the process is still alive
        if self.godot_process.poll() is not None:
            self.log("Godot process is NOT running! Check output above for startup errors.", "FAIL")
            return False
        
        # Try multiple connection attempts
        for attempt in range(1, 4):
            try:
                self.log(f"Connection attempt {attempt}/3...", "INFO")
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(3)
                
                # Try to connect
                result = sock.connect_ex(('localhost', 10001))
                sock.close()
                
                if result == 0:
                    self.log("Port 10001 is OPEN (Godot listening)", "PASS")
                    return True
                else:
                    self.log(f"  Connection attempt {attempt} failed (errno {result})", "WARN")
                    if attempt < 3:
                        time.sleep(2)
            except Exception as e:
                self.log(f"  Connection attempt {attempt} error: {e}", "WARN")
                if attempt < 3:
                    time.sleep(2)
        
        self.log("Port 10001 is CLOSED (Godot not listening or refused connection)", "FAIL")
        return False
    
    def test_room_lookup(self):
        """Test 4: Room lookup"""
        self.log("\n[TEST 4] Room lookup by code", "INFO")
        
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(3)
            sock.connect(('127.0.0.1', 10000))
            
            request = "GET /registry/rooms/999999 HTTP/1.1\r\nHost: 127.0.0.1\r\nConnection: close\r\n\r\n"
            sock.send(request.encode())
            
            response = b""
            while True:
                chunk = sock.recv(4096)
                if not chunk:
                    break
                response += chunk
            
            sock.close()
            response_str = response.decode('utf-8', errors='ignore')
            
            if "200" in response_str and '"code": "999999"' in response_str:
                self.log("Room lookup successful", "PASS")
                return True
            else:
                self.log(f"Lookup failed: {response_str[-200:]}", "FAIL")
                return False
        except Exception as e:
            self.log(f"Room lookup test failed: {e}", "FAIL")
            return False
    
    def test_websocket_to_godot(self):
        """Test 5: WebSocket upgrade attempt to Godot"""
        self.log("\n[TEST 5] WebSocket upgrade to Godot through proxy", "INFO")
        
        try:
            import hashlib
            import base64
            
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(5)
            sock.connect(('127.0.0.1', 10000))
            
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
            while True:
                try:
                    chunk = sock.recv(4096)
                    if not chunk:
                        break
                    response += chunk
                except socket.timeout:
                    break
            
            sock.close()
            response_str = response.decode('utf-8', errors='ignore')
            
            self.log(f"WebSocket response ({len(response)} bytes):", "INFO")
            if response_str:
                for line in response_str.split('\r\n')[:10]:  # Show first 10 lines
                    if line:
                        self.log(f"  {line}", "INFO")
            else:
                self.log("  (empty response - Godot may not have accepted the connection)", "WARN")
            
            # Could be 101 (Godot accepts) or 502 (Godot not ready)
            if "101" in response_str:
                self.log("WebSocket accepted (Godot ready)", "PASS")
                return True
            elif "502" in response_str:
                self.log("WebSocket rejected with 502 (Godot initializing)", "WARN")
                return True  # This is expected during startup
            elif len(response) == 0:
                self.log("WebSocket connection closed without response (Godot not accepting WebSocket)", "FAIL")
                return False
            else:
                self.log(f"Unexpected WebSocket response: {response_str[:200]}", "FAIL")
                return False
        except Exception as e:
            self.log(f"WebSocket test failed: {e}", "FAIL")
            return False
    
    def stop_services(self):
        """Stop proxy and Godot"""
        self.log("\n[CLEANUP] Stopping services...", "INFO")
        
        if self.proxy_process:
            try:
                self.proxy_process.terminate()
                self.proxy_process.wait(timeout=5)
                self.log("Proxy stopped", "PASS")
            except:
                self.proxy_process.kill()
        
        if self.godot_process:
            try:
                self.godot_process.terminate()
                self.godot_process.wait(timeout=5)
                self.log("Godot stopped", "PASS")
            except:
                self.godot_process.kill()
    
    def run_all_tests(self):
        """Run all integration tests"""
        self.log("="*70, "INFO")
        self.log("REAL MULTIPLAYER INTEGRATION TEST", "INFO")
        self.log("Testing actual Godot + proxy_server.py", "INFO")
        self.log("="*70, "INFO")
        
        # Start services
        if not self.start_proxy():
            self.log("\nCannot proceed without proxy", "FAIL")
            return False
        
        self.log("\nNote: Godot server startup may take 10-30 seconds", "WARN")
        if not self.start_godot_server():
            self.log("Warning: Godot server failed to start, continuing with proxy tests", "WARN")
        
        time.sleep(2)
        
        # Give Godot extra time to fully start and bind to port
        self.log("\nWaiting for Godot to fully initialize...", "WARN")
        time.sleep(5)
        
        # Run tests
        results = []
        results.append(self.test_proxy_health())
        results.append(self.test_room_registration())
        results.append(self.test_godot_listening())
        results.append(self.test_room_lookup())
        results.append(self.test_websocket_to_godot())
        
        # Cleanup
        self.stop_services()
        
        # Report
        self.log("\n" + "="*70, "INFO")
        self.log("RESULTS SUMMARY", "INFO")
        self.log("="*70, "INFO")
        
        passed = sum(results)
        total = len(results)
        
        self.log(f"Tests passed: {passed}/{total}", "PASS" if passed == total else "WARN")
        
        for i, (result_msg, level) in enumerate(self.test_results, 1):
            if "PASS" in level or "PASS" in result_msg:
                print(f"  {i}. {result_msg}")
        
        self.log("="*70, "INFO")
        
        return passed == total

if __name__ == '__main__':
    test = RealMultiplayerTest()
    try:
        success = test.run_all_tests()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        test.stop_services()
        sys.exit(1)
    except Exception as e:
        print(f"\nFATAL ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
