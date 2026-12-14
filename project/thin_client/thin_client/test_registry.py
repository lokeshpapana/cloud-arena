#!/usr/bin/env python3
"""
Test script to simulate two Godot clients registering and looking up rooms on the proxy.
This validates that room storage is working correctly.
"""

import requests
import json
import time
import sys

PROXY_URL = "http://127.0.0.1:10000"

def register_room(code, host_ip, port, host_name, max_players=8, current_players=1):
    """Register a room on the proxy"""
    url = f"{PROXY_URL}/registry/rooms/register"
    data = {
        "code": code,
        "host_ip": host_ip,
        "port": port,
        "host_name": host_name,
        "max_players": max_players,
        "current_players": current_players
    }
    
    print(f"[CLIENT A] Registering room {code}...")
    print(f"[CLIENT A] POST {url}")
    print(f"[CLIENT A] Body: {json.dumps(data)}")
    
    try:
        resp = requests.post(url, json=data, timeout=5)
        print(f"[CLIENT A] Response: {resp.status_code}")
        print(f"[CLIENT A] Body: {resp.text}")
        
        if resp.status_code != 200:
            print(f"[CLIENT A] ✗ FAILED: Got {resp.status_code}")
            return False
        
        body = resp.json()
        if body.get("ok"):
            print(f"[CLIENT A] ✓ Room {code} registered successfully")
            return True
        else:
            print(f"[CLIENT A] ✗ Server returned error: {body.get('error')}")
            return False
    except Exception as e:
        print(f"[CLIENT A] ✗ ERROR: {e}")
        return False

def lookup_room(code):
    """Look up a room on the proxy"""
    url = f"{PROXY_URL}/registry/rooms/{code}"
    
    print(f"\n[CLIENT B] Looking up room {code}...")
    print(f"[CLIENT B] GET {url}")
    
    try:
        resp = requests.get(url, timeout=5)
        print(f"[CLIENT B] Response: {resp.status_code}")
        print(f"[CLIENT B] Body: {resp.text}")
        
        if resp.status_code == 404:
            print(f"[CLIENT B] ✗ Room not found (404)")
            return None
        
        if resp.status_code != 200:
            print(f"[CLIENT B] ✗ Unexpected status: {resp.status_code}")
            return None
        
        body = resp.json()
        if body.get("ok"):
            print(f"[CLIENT B] ✓ Room {code} found!")
            print(f"[CLIENT B]   Host: {body.get('host')}")
            print(f"[CLIENT B]   Port: {body.get('port')}")
            print(f"[CLIENT B]   Host Name: {body.get('host_name')}")
            return body
        else:
            print(f"[CLIENT B] ✗ Server returned error: {body.get('error')}")
            return None
    except Exception as e:
        print(f"[CLIENT B] ✗ ERROR: {e}")
        return None

def send_heartbeat(code):
    """Send a heartbeat to keep room alive"""
    url = f"{PROXY_URL}/registry/rooms/heartbeat"
    data = {"code": code, "current_players": 1}
    
    try:
        resp = requests.post(url, json=data, timeout=5)
        return resp.status_code == 200
    except:
        return False

def main():
    print("=" * 60)
    print("CLOUD ARENA REGISTRY TEST")
    print("Simulating two clients: A (host) and B (joiner)")
    print("=" * 60)
    
    # Test 1: Client A creates and registers a room
    print("\n[PHASE 1] Client A creates room 123456")
    if not register_room("123456", "192.168.1.100", 10001, "PlayerA"):
        print("Test FAILED: Could not register room")
        return 1
    
    # Wait a moment
    time.sleep(0.5)
    
    # Test 2: Client B looks up the room
    print("\n[PHASE 2] Client B looks up room 123456")
    result = lookup_room("123456")
    if result is None:
        print("Test FAILED: Could not find room 123456")
        return 1
    
    # Verify host/port are correct
    if result.get("host") != "192.168.1.100" or result.get("port") != 10001:
        print(f"Test FAILED: Incorrect host/port in response")
        return 1
    
    # Test 3: Client A sends heartbeat
    print("\n[PHASE 3] Client A sends heartbeat")
    if not send_heartbeat("123456"):
        print("Warning: Heartbeat failed (but may still be OK)")
    else:
        print("✓ Heartbeat sent")
    
    # Test 4: Client B still finds the room after heartbeat
    print("\n[PHASE 4] Client B looks up room again after heartbeat")
    result = lookup_room("123456")
    if result is None:
        print("Test FAILED: Room disappeared after heartbeat")
        return 1
    
    print("\n" + "=" * 60)
    print("ALL TESTS PASSED!")
    print("=" * 60)
    return 0

if __name__ == "__main__":
    sys.exit(main())
