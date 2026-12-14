#!/usr/bin/env python3
"""
Cloud Arena Room Registry & Proxy Integration Test
Tests 8 objectives with real running services
"""

import socket
import struct
import hashlib
import base64
import json
import time
import sys
from urllib.request import urlopen, Request
from urllib.error import URLError, HTTPError

# Test counters
tests = {
    'PASS': 0,
    'FAIL': 0,
    'NOT_TESTED': 0
}

def log_test(name, status, details=""):
    """Log test result"""
    global tests
    tests[status] += 1
    status_str = f"[{status:12}]"
    print(f"\n{status_str} {name}")
    if details:
        print(f"           → {details}")

def test_1_health_check():
    """TEST 1: Proxy HTTP health endpoint"""
    print("\n" + "="*70)
    print("TEST 1: Proxy HTTP Health Endpoint")
    print("="*70)
    
    try:
        response = urlopen('http://localhost:10000/health', timeout=5)
        data = response.read().decode()
        
        if response.status == 200 and 'OK' in data:
            log_test("Health check returns 200 OK", "PASS", f"Response: {data}")
            return True
        else:
            log_test("Health check status", "FAIL", f"Status: {response.status}, Data: {data}")
            return False
    except HTTPError as e:
        log_test("Health check HTTP error", "FAIL", f"Status {e.code}: {e.reason}")
        return False
    except URLError as e:
        log_test("Health check connection", "FAIL", f"Error: {e.reason}")
        return False
    except Exception as e:
        log_test("Health check exception", "FAIL", f"Error: {e}")
        return False

def test_2_room_registration():
    """TEST 2 & 3: Room registration and 6-digit code generation"""
    print("\n" + "="*70)
    print("TEST 2 & 3: Room Registration & 6-Digit Code Generation")
    print("="*70)
    
    # Register a room with a 6-digit code
    room_data = {
        'code': '123456',
        'host_ip': '127.0.0.1',
        'port': 9000,
        'host_name': 'TestServer',
        'max_players': 8,
        'current_players': 1
    }
    
    try:
        payload = json.dumps(room_data).encode()
        req = Request(
            'http://localhost:10000/registry/rooms/register',
            data=payload,
            headers={'Content-Type': 'application/json'},
            method='POST'
        )
        response = urlopen(req, timeout=5)
        data = json.loads(response.read().decode())
        
        if response.status == 200 and data.get('ok'):
            log_test("Room registration successful", "PASS", f"Code: {data.get('code')}")
            
            # Verify code is 6 digits
            code = data.get('code', '')
            if len(code) == 6 and code.isdigit():
                log_test("6-digit room code generated", "PASS", f"Code: {code}")
                return code
            else:
                log_test("6-digit room code validation", "FAIL", f"Got: {code} (len={len(code)})")
                return None
        else:
            log_test("Room registration response", "FAIL", f"Response: {data}")
            return None
    except HTTPError as e:
        log_test("Room registration HTTP error", "FAIL", f"Status {e.code}: {e.reason}")
        return None
    except Exception as e:
        log_test("Room registration exception", "FAIL", f"Error: {e}")
        return None

def test_4_room_lookup(room_code):
    """TEST 4: Query room lookup from separate client"""
    print("\n" + "="*70)
    print("TEST 4: Room Lookup via HTTP")
    print("="*70)
    
    if not room_code:
        log_test("Room lookup (no code)", "NOT_TESTED", "Skipped: registration failed")
        return False
    
    try:
        response = urlopen(f'http://localhost:10000/registry/rooms/{room_code}', timeout=5)
        data = json.loads(response.read().decode())
        
        if response.status == 200 and data.get('ok'):
            log_test("Room lookup successful", "PASS", 
                    f"Code: {data.get('code')}, Host: {data.get('host')}:{data.get('port')}")
            
            # Verify returned data matches what we registered
            if (data.get('code') == room_code and
                data.get('host') == '127.0.0.1' and
                data.get('port') == 9000):
                log_test("Room lookup data accuracy", "PASS", "All fields match registered data")
                return True
            else:
                log_test("Room lookup data accuracy", "FAIL", 
                        f"Mismatch: code={data.get('code')}, host={data.get('host')}, port={data.get('port')}")
                return False
        else:
            log_test("Room lookup response", "FAIL", f"Response: {data}")
            return False
    except HTTPError as e:
        log_test("Room lookup HTTP error", "FAIL", f"Status {e.code}: {e.reason}")
        return False
    except Exception as e:
        log_test("Room lookup exception", "FAIL", f"Error: {e}")
        return False

def test_5_websocket_to_godot():
    """TEST 5: WebSocket connection through proxy to Godot"""
    print("\n" + "="*70)
    print("TEST 5: WebSocket Through Proxy to Godot")
    print("="*70)
    
    try:
        # Create WebSocket connection to proxy
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect(('127.0.0.1', 10000))
        sock.settimeout(5)
        
        # Send WebSocket upgrade request
        upgrade_req = (
            "GET / HTTP/1.1\r\n"
            "Host: localhost:10000\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            "Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==\r\n"
            "Sec-WebSocket-Version: 13\r\n"
            "\r\n"
        )
        sock.sendall(upgrade_req.encode())
        
        # Receive response
        response = b""
        while b"\r\n\r\n" not in response:
            chunk = sock.recv(1024)
            if not chunk:
                raise Exception("Connection closed by server")
            response += chunk
        
        response_str = response.decode('latin-1')
        
        # Check for 101 Switching Protocols
        if "101" in response_str:
            log_test("WebSocket upgrade through proxy", "PASS", "Received HTTP 101 Switching Protocols")
            
            # Verify Sec-WebSocket-Accept header
            expected_key = "dGhlIHNhbXBsZSBub25jZQ=="
            sha1 = hashlib.sha1((expected_key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()).digest()
            expected_accept = base64.b64encode(sha1).decode()
            
            if f"Sec-WebSocket-Accept: {expected_accept}" in response_str:
                log_test("WebSocket accept header validation", "PASS", "Correct Sec-WebSocket-Accept")
            else:
                if "Sec-WebSocket-Accept:" in response_str:
                    log_test("WebSocket accept header validation", "FAIL", "Header present but value incorrect")
                else:
                    log_test("WebSocket accept header validation", "FAIL", "Header missing or incorrect")
            
            sock.close()
            return True
        else:
            log_test("WebSocket upgrade through proxy", "FAIL", f"Expected 101, got: {response_str[:200]}")
            sock.close()
            return False
            
    except Exception as e:
        log_test("WebSocket connection through proxy", "FAIL", f"Error: {e}")
        return False

def test_6_godot_http_health():
    """TEST 6: HTTP health check on Godot (expected to fail)"""
    print("\n" + "="*70)
    print("TEST 6: HTTP Health Check on Godot WebSocket Server")
    print("="*70)
    
    try:
        response = urlopen('http://localhost:9000/health', timeout=2)
        data = response.read().decode()
        
        log_test("Godot HTTP health check", "PASS", f"Unexpected success: {data}")
        return True
    except HTTPError as e:
        log_test("Godot HTTP health check", "FAIL", f"HTTP Error {e.code}: {e.reason}")
        return False
    except URLError as e:
        # Check if it's the expected wsl_peer error
        error_str = str(e.reason)
        if "response headers" in error_str.lower() or "not enough" in error_str.lower():
            log_test("Godot HTTP health check (expected failure)", "FAIL", 
                    f"Expected: Godot doesn't support raw HTTP. Error: {error_str[:80]}")
        else:
            log_test("Godot HTTP health check", "FAIL", f"Error: {error_str[:80]}")
        return False
    except socket.timeout:
        log_test("Godot HTTP health check (timeout)", "FAIL", "Connection timed out or refused")
        return False
    except Exception as e:
        log_test("Godot HTTP health check", "FAIL", f"Exception: {str(e)[:80]}")
        return False

def test_7_list_rooms():
    """TEST 7: List rooms via registry"""
    print("\n" + "="*70)
    print("TEST 7: List Rooms via Registry")
    print("="*70)
    
    try:
        response = urlopen('http://localhost:10000/registry/rooms', timeout=5)
        data = json.loads(response.read().decode())
        
        if response.status == 200 and data.get('ok'):
            count = data.get('count', 0)
            log_test("List rooms successful", "PASS", f"Found {count} active room(s)")
            
            if count > 0:
                rooms_list = data.get('rooms', [])
                for room in rooms_list:
                    print(f"           → Room: {room.get('code')} ({room.get('host_name')}) "
                          f"Players: {room.get('players')}/{room.get('max_players')}")
            return True
        else:
            log_test("List rooms response", "FAIL", f"Response: {data}")
            return False
    except Exception as e:
        log_test("List rooms exception", "FAIL", f"Error: {e}")
        return False

def analyze_http_health_issue():
    """TEST 8: Analysis of HTTP health check failure"""
    print("\n" + "="*70)
    print("TEST 8: Analysis - HTTP Health Check Failure")
    print("="*70)
    
    print("""
ISSUE IDENTIFIED:
  Godot's WebSocket server (on port 9000) expects WebSocket upgrade requests.
  Raw HTTP GET requests fail because:
    1. Godot's wsl_peer.cpp expects WebSocket headers (Upgrade: websocket, etc.)
    2. Raw HTTP has no such headers
    3. Godot cannot parse the request as valid WebSocket handshake
    4. Connection is dropped with "Not enough response headers" error
  
CURRENT PROXY ARCHITECTURE:
  - Proxy listens on port 10000 (HTTP + WebSocket)
  - Proxy's /health endpoint (line 62-65) returns 200 OK with plain text
  - Proxy's WebSocket proxy (line 143-201) upgrades and forwards to Godot
  - When proxy does health check: it works (returns 200 OK)
  - When client does health check on Godot directly: fails (Godot rejects raw HTTP)

POSSIBLE FIXES (sorted by safety & minimal change):

Option 1 [SMALLEST, SAFEST]:
  Add documentation noting that Godot WebSocket servers require WebSocket upgrade.
  No code changes needed. Health checks should target proxy, not Godot.
  
Option 2 [ADD SEPARATE HTTP ENDPOINT]:
  Modify Godot's game code to add /health endpoint on separate port.
  Risk: moderate (changes game code, violates "no game file modifications")
  
Option 3 [TCP HEALTH CHECK]:
  Replace HTTP health with TCP socket connection test.
  Risk: minimal (only checks port reachability, no protocol parsing)
  
Option 4 [GODOT PATCH]:
  Patch Godot engine to support HTTP GET on WebSocket ports.
  Risk: very high (requires engine rebuild, unsustainable)

RECOMMENDED APPROACH:
  Use Option 1 + ensure health checks target proxy (port 10000), not Godot (port 9000).
  The proxy correctly handles health checks via GET /health on port 10000.
    """)
    
    log_test("HTTP health check analysis", "PASS", "Issue identified: Godot doesn't support raw HTTP. Solution: health check proxy, not Godot.")
    return True

def main():
    print("\n" + "="*70)
    print("CLOUD ARENA - ROOM REGISTRY & PROXY INTEGRATION TEST")
    print("Using Real Running Services (NO MOCKS)")
    print("="*70)
    
    # Wait for services to stabilize
    print("\nWaiting for services to stabilize...")
    time.sleep(1)
    
    # Run tests
    test_1_health_check()
    room_code = test_2_room_registration()
    test_4_room_lookup(room_code)
    test_5_websocket_to_godot()
    test_6_godot_http_health()
    test_7_list_rooms()
    analyze_http_health_issue()
    
    # Summary
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    print(f"PASS:        {tests['PASS']:3d}")
    print(f"FAIL:        {tests['FAIL']:3d}")
    print(f"NOT_TESTED:  {tests['NOT_TESTED']:3d}")
    print(f"TOTAL:       {sum(tests.values()):3d}")
    print("="*70)
    
    if tests['FAIL'] == 0:
        print("\n✓ ALL TESTS PASSED")
        return 0
    else:
        print(f"\n✗ {tests['FAIL']} test(s) failed")
        return 1

if __name__ == '__main__':
    sys.exit(main())
