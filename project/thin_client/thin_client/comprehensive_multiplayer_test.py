#!/usr/bin/env python3
"""
Comprehensive Cloud Arena Multiplayer Test Suite
Tests all critical components for multiplayer functionality
"""

import socket
import threading
import time
import json
import subprocess
import os
import sys
import signal
from datetime import datetime

class TestRunner:
    def __init__(self):
        self.tests_run = 0
        self.tests_passed = 0
        self.tests_failed = 0
        self.failures = []
        self.proxy_process = None
        
    def log(self, msg, level="INFO"):
        timestamp = datetime.now().strftime("%H:%M:%S")
        colors = {
            "INFO": "\033[94m",
            "PASS": "\033[92m",
            "FAIL": "\033[91m",
            "WARN": "\033[93m",
            "END": "\033[0m"
        }
        color = colors.get(level, "")
        end_color = colors["END"]
        print(f"[{timestamp}] {color}[{level:6}]{end_color} {msg}")
    
    def test(self, name, fn):
        """Run a single test"""
        self.tests_run += 1
        self.log(f"\n{'='*60}", "INFO")
        self.log(f"TEST {self.tests_run}: {name}", "INFO")
        self.log('='*60, "INFO")
        
        try:
            result = fn()
            if result:
                self.tests_passed += 1
                self.log(f"✓ PASS", "PASS")
            else:
                self.tests_failed += 1
                self.failures.append(name)
                self.log(f"✗ FAIL", "FAIL")
        except Exception as e:
            self.tests_failed += 1
            self.failures.append(f"{name}: {str(e)}")
            self.log(f"✗ FAIL: {e}", "FAIL")
        
        return result
    
    def start_proxy(self):
        """Start the proxy server"""
        self.log("Starting proxy server on port 10000...", "INFO")
        env = os.environ.copy()
        env['PORT'] = '10000'
        env['GODOT_PORT'] = '10001'
        
        self.proxy_process = subprocess.Popen(
            [sys.executable, 'proxy_server.py'],
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True
        )
        
        time.sleep(2)  # Wait for startup
        
        if self.proxy_process.poll() is not None:
            self.log("ERROR: Proxy failed to start", "FAIL")
            return False
        
        self.log("✓ Proxy started", "PASS")
        return True
    
    def stop_proxy(self):
        """Stop the proxy server"""
        if self.proxy_process:
            self.log("Stopping proxy server...", "INFO")
            self.proxy_process.terminate()
            try:
                self.proxy_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.proxy_process.kill()
            self.log("✓ Proxy stopped", "PASS")
    
    def test_1_proxy_health(self):
        """Test 1: Proxy health endpoint"""
        self.log("Testing proxy health endpoint...", "INFO")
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
            
            if "200 OK" in response_str and "OK - Cloud Arena Proxy" in response_str:
                self.log("Health endpoint: 200 OK", "PASS")
                return True
            else:
                self.log(f"Unexpected response: {response_str[:200]}", "FAIL")
                return False
        except Exception as e:
            self.log(f"Connection failed: {e}", "FAIL")
            return False
    
    def test_2_room_registration(self):
        """Test 2: Room registration"""
        self.log("Testing room registration...", "INFO")
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(3)
            sock.connect(('127.0.0.1', 10000))
            
            room_data = {
                "code": "111111",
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
            
            if "200 OK" in response_str and '"ok": true' in response_str:
                self.log("Room registered successfully", "PASS")
                return True
            else:
                self.log(f"Registration failed: {response_str[-200:]}", "FAIL")
                return False
        except Exception as e:
            self.log(f"Registration error: {e}", "FAIL")
            return False
    
    def test_3_room_lookup(self):
        """Test 3: Room lookup by code"""
        self.log("Testing room lookup...", "INFO")
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(3)
            sock.connect(('127.0.0.1', 10000))
            
            request = "GET /registry/rooms/111111 HTTP/1.1\r\nHost: 127.0.0.1\r\nConnection: close\r\n\r\n"
            sock.send(request.encode())
            
            response = b""
            while True:
                chunk = sock.recv(4096)
                if not chunk:
                    break
                response += chunk
            
            sock.close()
            response_str = response.decode('utf-8', errors='ignore')
            
            if "200 OK" in response_str and '"code": "111111"' in response_str:
                self.log("Room lookup successful", "PASS")
                return True
            else:
                self.log(f"Lookup failed: {response_str[-200:]}", "FAIL")
                return False
        except Exception as e:
            self.log(f"Lookup error: {e}", "FAIL")
            return False
    
    def test_4_room_listing(self):
        """Test 4: List all rooms"""
        self.log("Testing room listing...", "INFO")
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(3)
            sock.connect(('127.0.0.1', 10000))
            
            request = "GET /registry/rooms HTTP/1.1\r\nHost: 127.0.0.1\r\nConnection: close\r\n\r\n"
            sock.send(request.encode())
            
            response = b""
            while True:
                chunk = sock.recv(4096)
                if not chunk:
                    break
                response += chunk
            
            sock.close()
            response_str = response.decode('utf-8', errors='ignore')
            
            if "200 OK" in response_str and '"ok": true' in response_str and '"rooms"' in response_str:
                self.log("Room listing successful", "PASS")
                return True
            else:
                self.log(f"Listing failed: {response_str[-200:]}", "FAIL")
                return False
        except Exception as e:
            self.log(f"Listing error: {e}", "FAIL")
            return False
    
    def test_5_websocket_upgrade(self):
        """Test 5: WebSocket upgrade (should fail gracefully - Godot not running)"""
        self.log("Testing WebSocket upgrade attempt...", "INFO")
        try:
            import hashlib
            import base64
            
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(3)
            sock.connect(('127.0.0.1', 10000))
            
            key = base64.b64encode(os.urandom(16)).decode()
            request = (
                f"GET / HTTP/1.1\r\n"
                f"Host: 127.0.0.1\r\n"
                f"Upgrade: websocket\r\n"
                f"Connection: Upgrade\r\n"
                f"Sec-WebSocket-Key: {key}\r\n"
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
            
            # Should return 502 because Godot isn't running
            if "502" in response_str:
                self.log("WebSocket properly rejected (Godot unavailable)", "PASS")
                return True
            elif "101" in response_str:
                self.log("WebSocket accepted (Godot running) - unexpected but valid", "WARN")
                return True
            else:
                self.log(f"Unexpected response: {response_str[:200]}", "FAIL")
                return False
        except Exception as e:
            self.log(f"WebSocket test error: {e}", "FAIL")
            return False
    
    def test_6_multiple_rooms(self):
        """Test 6: Multiple rooms registration"""
        self.log("Testing multiple room registration...", "INFO")
        try:
            codes = ["222222", "333333", "444444"]
            all_ok = True
            
            for code in codes:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(3)
                sock.connect(('127.0.0.1', 10000))
                
                room_data = {
                    "code": code,
                    "host_ip": "127.0.0.1",
                    "port": 10001 + int(code[-1]),
                    "host_name": f"Host_{code}",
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
                
                if "200 OK" not in response_str or '"ok": true' not in response_str:
                    all_ok = False
                    self.log(f"  ✗ Failed to register room {code}", "FAIL")
                else:
                    self.log(f"  ✓ Registered room {code}", "PASS")
            
            return all_ok
        except Exception as e:
            self.log(f"Multiple rooms error: {e}", "FAIL")
            return False
    
    def test_7_concurrent_lookups(self):
        """Test 7: Concurrent room lookups"""
        self.log("Testing concurrent lookups...", "INFO")
        try:
            results = []
            
            def lookup_room(code):
                try:
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    sock.settimeout(3)
                    sock.connect(('127.0.0.1', 10000))
                    
                    request = f"GET /registry/rooms/{code} HTTP/1.1\r\nHost: 127.0.0.1\r\nConnection: close\r\n\r\n"
                    sock.send(request.encode())
                    
                    response = b""
                    while True:
                        chunk = sock.recv(4096)
                        if not chunk:
                            break
                        response += chunk
                    
                    sock.close()
                    return "200 OK" in response.decode('utf-8', errors='ignore')
                except:
                    return False
            
            threads = []
            for code in ["111111", "222222", "333333", "444444"]:
                t = threading.Thread(target=lambda c=code: results.append(lookup_room(c)))
                threads.append(t)
                t.start()
            
            for t in threads:
                t.join(timeout=10)
            
            if len(results) == 4 and all(results):
                self.log(f"All 4 concurrent lookups succeeded", "PASS")
                return True
            else:
                self.log(f"Some lookups failed: {results}", "FAIL")
                return False
        except Exception as e:
            self.log(f"Concurrent test error: {e}", "FAIL")
            return False
    
    def test_8_heartbeat(self):
        """Test 8: Room heartbeat"""
        self.log("Testing room heartbeat...", "INFO")
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(3)
            sock.connect(('127.0.0.1', 10000))
            
            heartbeat_data = {
                "code": "111111",
                "current_players": 2
            }
            
            body = json.dumps(heartbeat_data)
            request = (
                "POST /registry/rooms/heartbeat HTTP/1.1\r\n"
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
            
            if "200 OK" in response_str and '"ok": true' in response_str:
                self.log("Heartbeat sent successfully", "PASS")
                return True
            else:
                self.log(f"Heartbeat failed: {response_str[-200:]}", "FAIL")
                return False
        except Exception as e:
            self.log(f"Heartbeat error: {e}", "FAIL")
            return False
    
    def run_all(self):
        """Run all tests"""
        self.log("CLOUD ARENA - COMPREHENSIVE MULTIPLAYER TEST SUITE", "INFO")
        self.log("Starting test run...", "INFO")
        
        # Start proxy
        if not self.start_proxy():
            self.log("Cannot start proxy - aborting tests", "FAIL")
            return False
        
        try:
            time.sleep(1)  # Give proxy time to start
            
            # Run tests
            self.test("Proxy Health Endpoint", self.test_1_proxy_health)
            self.test("Room Registration", self.test_2_room_registration)
            self.test("Room Lookup", self.test_3_room_lookup)
            self.test("Room Listing", self.test_4_room_listing)
            self.test("WebSocket Upgrade", self.test_5_websocket_upgrade)
            self.test("Multiple Rooms", self.test_6_multiple_rooms)
            self.test("Concurrent Lookups", self.test_7_concurrent_lookups)
            self.test("Room Heartbeat", self.test_8_heartbeat)
            
        finally:
            self.stop_proxy()
        
        # Print summary
        self.log(f"\n{'='*60}", "INFO")
        self.log("TEST SUMMARY", "INFO")
        self.log(f"{'='*60}", "INFO")
        self.log(f"Tests run:    {self.tests_run}", "INFO")
        self.log(f"Tests passed: {self.tests_passed}", "PASS" if self.tests_passed == self.tests_run else "WARN")
        self.log(f"Tests failed: {self.tests_failed}", "FAIL" if self.tests_failed > 0 else "PASS")
        
        if self.failures:
            self.log(f"\nFailed tests:", "WARN")
            for failure in self.failures:
                self.log(f"  - {failure}", "FAIL")
        
        self.log(f"{'='*60}", "INFO")
        
        return self.tests_failed == 0


if __name__ == '__main__':
    runner = TestRunner()
    success = runner.run_all()
    sys.exit(0 if success else 1)
