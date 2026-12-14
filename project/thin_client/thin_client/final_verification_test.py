#!/usr/bin/env python3
"""
Final Verification Test - Simplified direct tests without subprocess issues
"""

import socket
import json
import time
import sys
import os

def log_pass(msg):
    print(f"✓ PASS: {msg}")

def log_fail(msg):
    print(f"✗ FAIL: {msg}")

def log_info(msg):
    print(f"  INFO: {msg}")

def test_connection(host, port, timeout=3):
    """Test basic socket connection"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        sock.connect((host, port))
        sock.close()
        return True
    except:
        return False

def test_http_endpoint(host, port, path, expected_status="200"):
    """Test HTTP endpoint"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(3)
        sock.connect((host, port))
        
        request = f"GET {path} HTTP/1.1\r\nHost: {host}\r\nConnection: close\r\n\r\n"
        sock.send(request.encode())
        
        response = b""
        while True:
            chunk = sock.recv(4096)
            if not chunk:
                break
            response += chunk
        
        sock.close()
        response_str = response.decode('utf-8', errors='ignore')
        
        return expected_status in response_str, response_str
    except Exception as e:
        return False, str(e)

def test_registry_registration(host, port, code):
    """Test room registration"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(3)
        sock.connect((host, port))
        
        room_data = {
            "code": code,
            "host_ip": "127.0.0.1",
            "port": 10001,
            "host_name": "TestServer",
            "max_players": 8,
            "current_players": 1
        }
        
        body = json.dumps(room_data)
        request = (
            "POST /registry/rooms/register HTTP/1.1\r\n"
            f"Host: {host}\r\n"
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
        
        return "200" in response_str and '"ok": true' in response_str, response_str
    except Exception as e:
        return False, str(e)

def main():
    print("="*60)
    print("CLOUD ARENA - FINAL VERIFICATION TEST")
    print("="*60)
    
    # Manual proxy startup for testing
    print("\n[SETUP] Starting proxy server manually...")
    print("        Run this in another terminal:")
    print("        cd C:\\Users\\rdeek\\Desktop\\sem5\\cloud\\project\\thin_client\\thin_client")
    print("        set PORT=10000")
    print("        set GODOT_PORT=10001")
    print("        python proxy_server.py")
    print("")
    
    input("Press ENTER when proxy is running on port 10000...")
    
    # TEST 1: Connection
    print("\n[TEST 1] Testing proxy connectivity...")
    if test_connection('127.0.0.1', 10000):
        log_pass("Proxy is listening on port 10000")
    else:
        log_fail("Cannot connect to proxy on port 10000")
        return False
    
    # TEST 2: Health
    print("\n[TEST 2] Testing health endpoint...")
    success, response = test_http_endpoint('127.0.0.1', 10000, '/health')
    if success:
        log_pass("Health endpoint responds with 200 OK")
        log_info(response[:200])
    else:
        log_fail(f"Health endpoint failed: {response[:200]}")
        return False
    
    # TEST 3: Room registration
    print("\n[TEST 3] Testing room registration...")
    success, response = test_registry_registration('127.0.0.1', 10000, '654321')
    if success:
        log_pass("Room registered successfully")
        log_info("Code: 654321")
    else:
        log_fail(f"Room registration failed: {response[:200]}")
        return False
    
    # TEST 4: Room lookup
    print("\n[TEST 4] Testing room lookup...")
    success, response = test_http_endpoint('127.0.0.1', 10000, '/registry/rooms/654321', '200')
    if success and '"code": "654321"' in response:
        log_pass("Room lookup successful")
        log_info("Found room 654321")
    else:
        log_fail(f"Room lookup failed: {response[:200]}")
        return False
    
    # TEST 5: Multiple room registrations
    print("\n[TEST 5] Testing multiple room registrations...")
    codes = ['111111', '222222', '333333']
    all_ok = True
    for code in codes:
        success, _ = test_registry_registration('127.0.0.1', 10000, code)
        if success:
            log_pass(f"Registered room {code}")
        else:
            log_fail(f"Failed to register room {code}")
            all_ok = False
    
    if not all_ok:
        return False
    
    # TEST 6: Room list
    print("\n[TEST 6] Testing room list endpoint...")
    success, response = test_http_endpoint('127.0.0.1', 10000, '/registry/rooms', '200')
    if success and '"rooms"' in response:
        log_pass("Room list endpoint works")
        # Count rooms in response
        count = response.count('"code"')
        log_info(f"Found {count} rooms in registry")
    else:
        log_fail(f"Room list failed: {response[:200]}")
        return False
    
    # TEST 7: WebSocket attempt (should fail gracefully since Godot isn't running)
    print("\n[TEST 7] Testing WebSocket upgrade (Godot not running)...")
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
        
        if "502" in response_str:
            log_pass("WebSocket properly rejected (Godot unavailable)")
            log_info("Returns 502 Bad Gateway as expected")
        elif "101" in response_str:
            log_pass("WebSocket accepted (Godot is running!)")
        else:
            log_fail(f"Unexpected WebSocket response: {response_str[:200]}")
            return False
    except Exception as e:
        log_fail(f"WebSocket test error: {e}")
        return False
    
    # TEST 8: Concurrent connections
    print("\n[TEST 8] Testing concurrent connections...")
    import threading
    results = []
    
    def concurrent_lookup(code):
        success, _ = test_http_endpoint('127.0.0.1', 10000, f'/registry/rooms/{code}', '200')
        results.append(success)
    
    threads = []
    for code in ['111111', '222222', '333333']:
        t = threading.Thread(target=concurrent_lookup, args=(code,))
        threads.append(t)
        t.start()
    
    for t in threads:
        t.join(timeout=10)
    
    if len(results) == 3 and all(results):
        log_pass(f"All 3 concurrent lookups succeeded")
    else:
        log_fail(f"Some concurrent lookups failed: {results}")
        return False
    
    print("\n" + "="*60)
    print("✓ ALL TESTS PASSED")
    print("="*60)
    print("\n[SUMMARY]")
    print("✓ Proxy server working")
    print("✓ Health endpoint responding")
    print("✓ Room registration working")
    print("✓ Room lookup working")
    print("✓ Multiple rooms supported")
    print("✓ Room listing API working")
    print("✓ WebSocket upgrade handled correctly")
    print("✓ Concurrent connections working")
    print("\n[NEXT STEPS]")
    print("1. Start a Godot dedicated server on port 10001")
    print("2. Connect clients through the proxy")
    print("3. Test multiplayer gameplay")
    print("4. Build production APK")
    print("5. Deploy to Render.com")
    
    return True

if __name__ == '__main__':
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n[INTERRUPTED] Test cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
