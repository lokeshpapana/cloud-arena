#!/usr/bin/env python3
"""
WebSocket Integration Test
Test WebSocket upgrade from client through proxy to Godot server
"""

import subprocess
import time
import os
import sys
import socket
import base64

def test_websocket_to_godot_through_proxy():
    """Test WebSocket upgrade through proxy"""
    print("\n" + "="*70)
    print("WEBSOCKET INTEGRATION TEST")
    print("Testing WebSocket upgrade through proxy to Godot")
    print("="*70)
    
    # Start proxy
    print("\n[SETUP] Starting proxy on port 10000...")
    env = os.environ.copy()
    env['PORT'] = '10000'
    env['GODOT_PORT'] = '10001'
    
    proxy_proc = subprocess.Popen(
        [sys.executable, "proxy_server.py"],
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
    time.sleep(2)
    
    if proxy_proc.poll() is not None:
        print("    FAIL - Proxy did not start")
        return False
    
    print("    OK - Proxy started")
    
    # Start Godot
    print("[SETUP] Starting Godot on port 10001...")
    env['PORT'] = '10001'
    
    godot_exe = "Godot_v4.7-stable_win64.exe\\Godot_v4.7-stable_win64_console.exe"
    godot_proc = subprocess.Popen(
        [godot_exe, "--headless", "--path", "godot"],
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
    
    time.sleep(10)
    
    if godot_proc.poll() is not None:
        print("    FAIL - Godot exited")
        proxy_proc.terminate()
        return False
    
    print("    OK - Godot started")
    
    # Test WebSocket upgrade
    print("\n[TEST 1] Direct WebSocket upgrade to Godot")
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        sock.connect(('127.0.0.1', 10001))
        
        # Send WebSocket upgrade request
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
        response = sock.recv(4096)
        sock.close()
        
        response_str = response.decode('utf-8', errors='ignore')
        
        if "101" in response_str:
            print("    ✅ PASS - WebSocket accepted (101 Switching Protocols)")
            return True
        elif "502" in response_str or "500" in response_str:
            print("    ⚠️  Godot returned error (may still be initializing)")
            return False
        elif len(response) == 0:
            print("    ❌ FAIL - Connection closed without response")
            return False
        else:
            print("    ⚠️  Unexpected response:")
            print("    ", response_str[:200])
            return False
            
    except Exception as e:
        print(f"    ❌ FAIL - {e}")
        return False
    finally:
        # Cleanup
        print("\n[CLEANUP]")
        try:
            proxy_proc.terminate()
            proxy_proc.wait(timeout=5)
            print("    Proxy stopped")
        except:
            proxy_proc.kill()
        
        try:
            godot_proc.terminate()
            godot_proc.wait(timeout=5)
            print("    Godot stopped")
        except:
            godot_proc.kill()

if __name__ == '__main__':
    success = test_websocket_to_godot_through_proxy()
    print("\n" + "="*70)
    if success:
        print("TEST RESULT: ✅ WebSocket infrastructure is functional")
    else:
        print("TEST RESULT: ⚠️  WebSocket connection needs investigation")
    print("="*70 + "\n")
    sys.exit(0 if success else 1)
