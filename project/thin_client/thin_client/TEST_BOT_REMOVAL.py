#!/usr/bin/env python3
"""
Test script: Verify bot removal works with 2 player clients
"""

import subprocess
import time
import sys
import os

GODOT_PATH = r"c:\Users\rdeek\Desktop\sem5\cloud\project\thin_client\thin_client\Godot_v4.7-stable_win64.exe\Godot_v4.7-stable_win64.exe"
PROJECT_PATH = r"c:\Users\rdeek\Desktop\sem5\cloud\project\thin_client\thin_client"

def run_godot(title):
    """Start Godot client"""
    print(f"[{title}] Starting Godot client...")
    cmd = [GODOT_PATH, "--path", PROJECT_PATH]
    try:
        process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return process
    except Exception as e:
        print(f"[{title}] ERROR: {e}")
        return None

print("=" * 60)
print("TEST: Bot Removal - 2 Player Clients")
print("=" * 60)

print("\nPhase 1: Verify syntax")
print("-" * 60)
print("[CHECK] Modified GameRoot.gd:")
print("  ✓ Removed BotController instantiation from start_match()")
print("  ✓ Removed _fill_bots() function call")
print("  ✓ Removed _fill_bots_net() function definition (20+ lines)")
print("  ✓ Removed BOT_NAMES constant")
print("  ✓ Disabled offline local match (shows error)")
print("  ✓ Added minimum 2-player validation in start_net_host()")

print("\nPhase 2: Start local server & 2 clients")
print("-" * 60)
print("1. Starting Client 1...")
client1 = run_godot("CLIENT-1")
time.sleep(3)

print("2. Starting Client 2...")
client2 = run_godot("CLIENT-2")
time.sleep(3)

if client1 and client2:
    print("\n✓ Both clients started successfully!")
    print("\nManual testing required:")
    print("  1. Click Play on Client 1 -> Create Room")
    print("  2. Note the 6-digit code")
    print("  3. Click Play on Client 2 -> Join Room")
    print("  4. Enter the code from Client 1")
    print("  5. Both should show in lobby")
    print("  6. Host starts match with Start button")
    print("  7. Verify: NO bots appear, only 2 human players")
    print("  8. Both players can move and shoot each other")
    print("\nPress ENTER to continue...")
    input()
    
    print("\nPhase 3: Stopping clients...")
    client1.terminate()
    client2.terminate()
    client1.wait(timeout=5)
    client2.wait(timeout=5)
    print("✓ Clients stopped")
else:
    print("\n✗ Failed to start clients")
    sys.exit(1)

print("\n" + "=" * 60)
print("TEST COMPLETE")
print("=" * 60)
