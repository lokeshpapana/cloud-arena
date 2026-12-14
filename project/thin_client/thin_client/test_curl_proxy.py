#!/usr/bin/env python3
import requests
import json

# Test POST to registry
url = "http://127.0.0.1:10000/registry/rooms/register"
payload = {
    "code": "234567",
    "host_ip": "127.0.0.1",
    "port": 10001,
    "host_name": "TestHost",
    "max_players": 8,
    "current_players": 1
}

print(f"[TEST] Sending POST to {url}")
print(f"[TEST] Payload: {json.dumps(payload)}")

try:
    response = requests.post(url, json=payload)
    print(f"\n[TEST] Response Status: {response.status_code}")
    print(f"[TEST] Response Headers: {dict(response.headers)}")
    print(f"[TEST] Content-Length Header: {response.headers.get('Content-Length')}")
    print(f"[TEST] Response Body Length: {len(response.content)} bytes")
    print(f"[TEST] Response Body: {response.text}")
    
    if response.text:
        try:
            data = response.json()
            print(f"[TEST] Parsed JSON: {data}")
        except:
            print(f"[TEST] Failed to parse response as JSON")
except Exception as e:
    print(f"[ERROR] {e}")
