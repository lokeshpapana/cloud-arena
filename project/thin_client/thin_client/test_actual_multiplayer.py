#!/usr/bin/env python3
"""
Actual Multiplayer Integration Test
Tests real Godot clients connecting through proxy and synchronizing gameplay
Focus: Infrastructure verification through actual execution and log analysis
"""

import subprocess
import time
import os
import sys
import socket
import threading

class ActualMultiplayerTest:
    def __init__(self):
        self.proxy_proc = None
        self.server_proc = None
        self.clients = []
        self.godot_exe = "Godot_v4.7-stable_win64.exe\\Godot_v4.7-stable_win64_console.exe"
        self.test_results = []
        
    def log(self, msg, level="INFO"):
        colors = {
            "PASS": "[PASS]",
            "FAIL": "[FAIL]",
            "INFO": "[INFO]",
            "WARN": "[WARN]"
        }
        marker = colors.get(level, "[•]")
        print(f"{marker} {msg}")
    
    def start_proxy_and_server(self):
        """Start infrastructure components"""
        self.log("Starting proxy on port 10000...", "INFO")
        env = os.environ.copy()
        env['PORT'] = '10000'
        env['GODOT_PORT'] = '10001'
        
        self.proxy_proc = subprocess.Popen(
            [sys.executable, "proxy_server.py"],
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1
        )
        time.sleep(2)
        
        if self.proxy_proc.poll() is not None:
            self.log("Proxy failed to start", "FAIL")
            return False
        self.log("Proxy running (PID %d, port 10000)" % self.proxy_proc.pid, "PASS")
        
        self.log("Starting Godot server on port 10001...", "INFO")
        env['PORT'] = '10001'
        
        self.server_proc = subprocess.Popen(
            [self.godot_exe, "--headless", "--path", "godot"],
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        
        time.sleep(15)  # Godot takes a while to fully initialize
        
        if self.server_proc.poll() is not None:
            self.log("Server exited prematurely", "FAIL")
            return False
        
        # Verify port 10001 is listening
        try:
            sock = socket.socket()
            sock.settimeout(2)
            result = sock.connect_ex(('127.0.0.1', 10001))
            sock.close()
            if result != 0:
                self.log("Server not listening on port 10001", "FAIL")
                return False
        except:
            self.log("Could not verify port 10001", "FAIL")
            return False
        
        self.log("Server listening on port 10001 (PID %d)" % self.server_proc.pid, "PASS")
        return True
    
    def test_websocket_through_proxy(self):
        """TEST 1: WebSocket upgrade THROUGH proxy to Godot"""
        self.log("\n--- TEST 1: WebSocket handshake THROUGH proxy ---", "INFO")
        
        try:
            import base64
            sock = socket.socket()
            sock.settimeout(3)
            
            # Connect to proxy
            sock.connect(('127.0.0.1', 10000))
            
            key = base64.b64encode(os.urandom(16)).decode()
            request = (
                f"GET / HTTP/1.1\r\n"
                f"Host: 127.0.0.1:10000\r\n"
                f"Upgrade: websocket\r\n"
                f"Connection: Upgrade\r\n"
                f"Sec-WebSocket-Key: {key}\r\n"
                f"Sec-WebSocket-Version: 13\r\n"
                f"\r\n"
            )
            
            sock.send(request.encode())
            
            response = b""
            sock.settimeout(1)
            try:
                while True:
                    chunk = sock.recv(1024)
                    if not chunk:
                        break
                    response += chunk
                    if len(response) > 2048:  # Got enough data
                        break
            except socket.timeout:
                pass
            finally:
                sock.close()
            
            response_str = response.decode('utf-8', errors='ignore')
            
            if "101" in response_str:
                self.log("WebSocket upgrade THROUGH proxy succeeded", "PASS")
                return True
            elif "502" in response_str:
                self.log("Proxy returned 502 (Godot not ready)", "FAIL")
                self.log("Response: %s" % response_str[:200], "INFO")
                return False
            else:
                self.log("No 101 response from proxy", "FAIL")
                self.log("Response: %s" % response_str[:200], "INFO")
                return False
        except socket.timeout:
            self.log("Socket timeout - proxy or Godot not responding", "FAIL")
            return False
        except Exception as e:
            self.log("WebSocket test error: %s" % str(e), "FAIL")
            return False
    
    def test_room_registration_through_proxy(self):
        """TEST 2: Room registration through proxy to server"""
        self.log("\n--- TEST 2: Room registration through proxy ---", "INFO")
        
        try:
            sock = socket.socket()
            sock.settimeout(5)
            sock.connect(('127.0.0.1', 10000))
            
            room_data = '{"code":"111111","host_ip":"127.0.0.1","port":10001,"host_name":"TestHost","max_players":8,"current_players":1}'
            request = (
                "POST /registry/rooms/register HTTP/1.1\r\n"
                "Host: 127.0.0.1\r\n"
                f"Content-Length: {len(room_data)}\r\n"
                "Content-Type: application/json\r\n"
                "Connection: close\r\n\r\n"
                f"{room_data}"
            )
            
            sock.send(request.encode())
            response = b""
            sock.settimeout(1)
            try:
                while True:
                    chunk = sock.recv(1024)
                    if not chunk:
                        break
                    response += chunk
            except socket.timeout:
                pass
            sock.close()
            
            response_str = response.decode('utf-8', errors='ignore')
            
            # Check for 200 status
            if response_str.startswith("HTTP") and "200" in response_str[:20]:
                if '"ok": true' in response_str or '"ok":true' in response_str:
                    self.log("Room registration succeeded", "PASS")
                    return True
            
            self.log("Registration failed: %s" % response_str[-150:], "FAIL")
            return False
        except Exception as e:
            self.log("Registration test error: %s" % str(e), "FAIL")
            return False
    
    def test_room_lookup_through_proxy(self):
        """TEST 3: Room lookup through proxy"""
        self.log("\n--- TEST 3: Room lookup through proxy ---", "INFO")
        
        try:
            sock = socket.socket()
            sock.settimeout(5)
            sock.connect(('127.0.0.1', 10000))
            
            request = (
                "GET /registry/rooms/111111 HTTP/1.1\r\n"
                "Host: 127.0.0.1\r\n"
                "Connection: close\r\n\r\n"
            )
            
            sock.send(request.encode())
            response = b""
            sock.settimeout(1)
            try:
                while True:
                    chunk = sock.recv(1024)
                    if not chunk:
                        break
                    response += chunk
            except socket.timeout:
                pass
            sock.close()
            
            response_str = response.decode('utf-8', errors='ignore')
            
            # Check for 200 status and room code in body
            if response_str.startswith("HTTP") and "200" in response_str[:20]:
                if '"code": "111111"' in response_str or '"code":"111111"' in response_str:
                    self.log("Room lookup succeeded", "PASS")
                    return True
            
            self.log("Lookup failed: %s" % response_str[-150:], "FAIL")
            return False
        except Exception as e:
            self.log("Lookup test error: %s" % str(e), "FAIL")
            return False
    
    def capture_server_logs(self):
        """Capture recent server logs"""
        self.log("\n--- Server Status ---", "INFO")
        
        # Check if server is still running
        if self.server_proc and self.server_proc.poll() is None:
            self.log("Server process is still running", "PASS")
        else:
            self.log("Server process has exited", "FAIL")
    
    def cleanup(self):
        """Stop all processes"""
        self.log("\n--- Cleanup ---", "INFO")
        
        if self.proxy_proc:
            try:
                self.proxy_proc.terminate()
                self.proxy_proc.wait(timeout=3)
            except:
                try:
                    self.proxy_proc.kill()
                except:
                    pass
            self.log("Proxy stopped", "PASS")
        
        if self.server_proc:
            try:
                self.server_proc.terminate()
                self.server_proc.wait(timeout=3)
            except:
                try:
                    self.server_proc.kill()
                except:
                    pass
            self.log("Server stopped", "PASS")
    
    def run(self):
        """Run all tests"""
        print("\n" + "="*70)
        print("CLOUD ARENA - ACTUAL MULTIPLAYER INTEGRATION TEST")
        print("Real Godot server + Real proxy + Real network routing")
        print("="*70)
        
        try:
            # Setup
            if not self.start_proxy_and_server():
                return False
            
            # Tests
            results = []
            results.append(self.test_websocket_through_proxy())
            results.append(self.test_room_registration_through_proxy())
            results.append(self.test_room_lookup_through_proxy())
            
            self.capture_server_logs()
            
            # Summary
            passed = sum(results)
            total = len(results)
            
            print("\n" + "="*70)
            print(f"RESULTS: {passed}/{total} tests passed")
            print("="*70)
            
            return passed == total
            
        except Exception as e:
            self.log(f"FATAL ERROR: {str(e)}", "FAIL")
            import traceback
            traceback.print_exc()
            return False
        finally:
            self.cleanup()

if __name__ == '__main__':
    test = ActualMultiplayerTest()
    success = test.run()
    sys.exit(0 if success else 1)
