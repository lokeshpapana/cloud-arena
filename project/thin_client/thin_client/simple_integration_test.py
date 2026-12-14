#!/usr/bin/env python3
"""
Simpler Integration Test - Focus on key functionality
"""

import subprocess
import time
import os
import sys

def run_command(cmd, cwd="."):
    """Run a shell command and return output"""
    try:
        result = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True, timeout=5)
        return result.returncode, result.stdout, result.stderr
    except Exception as e:
        return -1, "", str(e)

print("\n" + "="*70)
print("CLOUD ARENA - REAL INTEGRATION TEST")
print("="*70)

# Start proxy
print("\n[1] Starting proxy_server.py on port 10000...")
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
    sys.exit(1)

print("    PASS - Proxy started (PID %d)" % proxy_proc.pid)

# Start Godot
print("\n[2] Starting Godot dedicated server on port 10001...")
env['PORT'] = '10001'

godot_exe = "Godot_v4.7-stable_win64.exe\\Godot_v4.7-stable_win64_console.exe"
godot_proc = subprocess.Popen(
    [godot_exe, "--headless", "--path", "godot"],
    env=env,
    stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL
)

# Wait for Godot to start
print("    Waiting 10 seconds for Godot to fully initialize...")
time.sleep(10)

if godot_proc.poll() is not None:
    print("    FAIL - Godot exited prematurely")
else:
    print("    PASS - Godot server started (PID %d)" % godot_proc.pid)

# Check if Godot is listening
print("\n[3] Checking if Godot is listening on port 10001...")
returncode, stdout, stderr = run_command("netstat -ano | findstr :10001")
if returncode == 0 and "LISTENING" in stdout:
    print("    PASS - Port 10001 is LISTENING")
    print("    Output:", stdout.split('\n')[0][:100])
else:
    print("    FAIL - Port 10001 is NOT listening")

# Test proxy health
print("\n[4] Testing proxy health endpoint...")
try:
    response = subprocess.run(
        [sys.executable, "-c", """
import urllib.request
try:
    r = urllib.request.urlopen('http://127.0.0.1:10000/health', timeout=5)
    print(r.read().decode()[:100])
except Exception as e:
    print("ERROR:", str(e))
"""],
        capture_output=True,
        text=True,
        timeout=10
    )
    if "OK" in response.stdout:
        print("    PASS - Health endpoint returns OK")
    else:
        print("    FAIL - Health endpoint failed:", response.stdout[:100])
except Exception as e:
    print("    FAIL - Test error:", str(e))

# Test room registration
print("\n[5] Testing room registration through proxy...")
try:
    response = subprocess.run(
        [sys.executable, "-c", """
import urllib.request, json
data = json.dumps({
    "code": "123456",
    "host_ip": "127.0.0.1",
    "port": 10001,
    "host_name": "TestHost",
    "max_players": 8,
    "current_players": 1
}).encode()
req = urllib.request.Request('http://127.0.0.1:10000/registry/rooms/register',
    data=data, headers={'Content-Type': 'application/json'}, method='POST')
try:
    r = urllib.request.urlopen(req, timeout=5)
    print(r.read().decode()[:100])
except Exception as e:
    print("ERROR:", str(e))
"""],
        capture_output=True,
        text=True,
        timeout=10
    )
    if "ok" in response.stdout.lower():
        print("    PASS - Room registered")
    else:
        print("    FAIL - Room registration failed:", response.stdout[:100])
except Exception as e:
    print("    FAIL - Test error:", str(e))

# Test room lookup
print("\n[6] Testing room lookup...")
try:
    response = subprocess.run(
        [sys.executable, "-c", """
import urllib.request
try:
    r = urllib.request.urlopen('http://127.0.0.1:10000/registry/rooms/123456', timeout=5)
    print(r.read().decode()[:100])
except Exception as e:
    print("ERROR:", str(e))
"""],
        capture_output=True,
        text=True,
        timeout=10
    )
    if "123456" in response.stdout:
        print("    PASS - Room lookup successful")
    else:
        print("    FAIL - Room lookup failed:", response.stdout[:100])
except Exception as e:
    print("    FAIL - Test error:", str(e))

# Cleanup
print("\n[CLEANUP] Stopping services...")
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

print("\n" + "="*70)
print("TEST COMPLETE")
print("="*70)
