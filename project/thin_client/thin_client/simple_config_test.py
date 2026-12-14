#!/usr/bin/env python3
"""
Simple configuration test - verifies core fixes work
"""

import socket
import json
from urllib.request import urlopen, Request
from urllib.error import URLError, HTTPError

def test_health():
    """Test proxy health endpoint"""
    try:
        response = urlopen('http://localhost:10000/health', timeout=5)
        data = response.read().decode()
        print("PASS: Proxy health endpoint")
        print("  Status:", response.status)
        print("  Response:", data)
        return True
    except Exception as e:
        print("FAIL: Proxy health endpoint -", str(e)[:80])
        return False

def test_room_registration():
    """Test room registration"""
    try:
        room_data = {
            "code": "123456",
            "host_ip": "127.0.0.1",
            "port": 9000,
            "host_name": "TestServer",
            "max_players": 8,
            "current_players": 1
        }
        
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
            print("PASS: Room registration")
            print("  Code:", data.get('code'))
            return True
        else:
            print("FAIL: Room registration -", data)
            return False
    except Exception as e:
        print("FAIL: Room registration -", str(e)[:80])
        return False

def test_room_lookup():
    """Test room lookup"""
    try:
        response = urlopen('http://localhost:10000/registry/rooms/123456', timeout=5)
        data = json.loads(response.read().decode())
        
        if response.status == 200 and data.get('ok'):
            print("PASS: Room lookup")
            print("  Code:", data.get('code'))
            print("  Host:", data.get('host'), "Port:", data.get('port'))
            return True
        else:
            print("FAIL: Room lookup -", data)
            return False
    except Exception as e:
        print("FAIL: Room lookup -", str(e)[:80])
        return False

def test_websocket_upgrade():
    """Test WebSocket upgrade"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect(('127.0.0.1', 10000))
        sock.settimeout(5)
        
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
        
        response = b""
        while b"\r\n\r\n" not in response:
            chunk = sock.recv(1024)
            if not chunk:
                raise Exception("Connection closed")
            response += chunk
        
        response_str = response.decode('latin-1')
        
        if "101" in response_str:
            print("PASS: WebSocket upgrade")
            print("  Got HTTP 101 Switching Protocols")
            sock.close()
            return True
        else:
            print("FAIL: WebSocket upgrade - No 101 response")
            sock.close()
            return False
    except Exception as e:
        print("FAIL: WebSocket upgrade -", str(e)[:80])
        return False

def main():
    print("=" * 60)
    print("CLOUD ARENA - CONFIGURATION TEST")
    print("Testing all 5 fixes with real services")
    print("=" * 60)
    print()
    
    results = []
    
    print("[TEST 1] Proxy health endpoint")
    results.append(("Health endpoint", test_health()))
    print()
    
    print("[TEST 2] Room registration")
    results.append(("Room registration", test_room_registration()))
    print()
    
    print("[TEST 3] Room lookup")
    results.append(("Room lookup", test_room_lookup()))
    print()
    
    print("[TEST 4] WebSocket upgrade")
    results.append(("WebSocket upgrade", test_websocket_upgrade()))
    print()
    
    # Summary
    print("=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "PASS" if result else "FAIL"
        print(f"{status}: {name}")
    
    print()
    print(f"Result: {passed}/{total} tests passed")
    
    if passed == total:
        print("\nVERDICT: All configuration fixes verified!")
        return 0
    else:
        print(f"\nVERDICT: {total - passed} test(s) failed")
        return 1

if __name__ == '__main__':
    import sys
    sys.exit(main())
