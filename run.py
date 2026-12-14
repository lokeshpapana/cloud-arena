#!/usr/bin/env python3
import sys
import os
import argparse
import uvicorn
from pathlib import Path

# Ensure project root is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

from app.services.network_monitor import get_local_ip, get_active_interface
from app.config import DEFAULT_HOST, DEFAULT_PORT, UPLOADS_DIR, SHARED_DIR, DATA_DIR

def print_banner(host: str, port: int, local_ip: str, active_iface: str):
    access_url = f"http://{local_ip}:{port}"
    print("=" * 72)
    print(" ⚡ CLOUD ARENA — LOCAL DEVICE COMMUNICATION & RESEARCH PLATFORM ⚡ ")
    print("=" * 72)
    print(f" Local Host IP Address  : {local_ip}")
    print(f" Active Network Interface: {active_iface or 'Auto-detected'}")
    print(f" Server Listening On    : {host}:{port}")
    print(f" Mobile / Device Access : {access_url}")
    print("-" * 72)
    print(f" Uploads Directory       : {UPLOADS_DIR}")
    print(f" Shared Files Directory  : {SHARED_DIR}")
    print(f" Database Location       : {DATA_DIR / 'cloudarena.db'}")
    print("-" * 72)
    print(" ANDROID CONNECTION INSTRUCTIONS:")
    print(" 1. Ensure phone is on the same Wi-Fi network or connected to PC Hotspot.")
    print(f" 2. Open Chrome or Firefox on your phone and browse to: {access_url}")
    print(" 3. Phone will automatically register as an active CloudArena node.")
    print("=" * 72)
    print("Starting CloudArena server (Press Ctrl+C to terminate)...\n")

def main():
    parser = argparse.ArgumentParser(description="Start CloudArena Server on Fedora/Linux or Windows")
    parser.add_argument("--host", default=DEFAULT_HOST, help=f"Host address to bind (default: {DEFAULT_HOST})")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help=f"Port number (default: {DEFAULT_PORT})")
    parser.add_argument("--reload", action="store_true", help="Enable auto-reload for development")
    args = parser.parse_args()

    local_ip = get_local_ip()
    active_iface = get_active_interface(local_ip)
    print_banner(args.host, args.port, local_ip, active_iface)

    uvicorn.run("app.main:app", host=args.host, port=args.port, reload=args.reload)

if __name__ == "__main__":
    main()
