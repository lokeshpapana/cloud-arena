#!/usr/bin/env python3
import requests
import json

# Test with a different code to ensure it's a fresh test
url = "http://127.0.0.1:10000/registry/rooms/register"
payload = {
    "code": "555666",
    "host_ip": "127.0.0.1",
    "port": 10001,
    "host_name": "FreshTest",
    "max_players": 8,
    "current_players": 1
}

print(f"[FRESH_TEST] Sending POST with code 555666")
response = requests.post(url, json=payload)
print(f"[FRESH_TEST] Status: {response.status_code}")
print(f"[FRESH_TEST] Body: {response.text}")
