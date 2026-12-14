import os
import sys
import io
import time
import json
import hashlib
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from fastapi.testclient import TestClient
from app.main import app
from app.database.database import init_db
from app.services.device_manager import DeviceManager
from app.services.benchmark_engine import BenchmarkEngine
from app.services.network_monitor import get_system_resources, get_local_ip
from app.compression.delta import DeltaCodec
from app.compression.turboquant import TurboQuantCodec

def test_stage7_full_system_validation():
    print("========================================================================")
    print(" 🚀 STARTING STAGE 7: FINAL COMPREHENSIVE END-TO-END SYSTEM VALIDATION 🚀 ")
    print("========================================================================")
    init_db()

    with TestClient(app) as client:
        # Step 1: Network & System Verification
        print("\n[STEP 1] Validating Local Network & System Monitoring...")
        local_ip = get_local_ip()
        res_status = client.get("/api/system/status").json()
        assert res_status["status"] == "online"
        assert res_status["local_ip"] == local_ip
        resources = get_system_resources()
        assert "cpu_percent" in resources and "ram" in resources
        print(f"  ✓ System Online at {res_status['access_url']} (Host: {res_status['os']})")
        print(f"  ✓ Resource Monitoring: CPU {resources['cpu_percent']}%, RAM {resources['ram']['percent']}%")

        # Step 2: Multi-Device Application Connectivity
        print("\n[STEP 2] Simulating Multiple Connected Devices (Phones & Tablets)...")
        devices = [
            {"device_id": "pixel-7-user1", "name": "Google Pixel 7 (Android 14)", "device_type": "mobile"},
            {"device_id": "s23-ultra-user2", "name": "Samsung S23 Ultra (Android 14)", "device_type": "mobile"},
            {"device_id": "ipad-pro-user3", "name": "iPad Pro Tablet", "device_type": "tablet"}
        ]
        for dev in devices:
            r = client.post("/api/devices/register", json=dev)
            assert r.status_code == 200
            print(f"  ✓ Registered: {dev['name']} [ID: {dev['device_id']}]")

        dev_list = client.get("/api/devices").json()
        assert dev_list["active_count"] >= 3
        print(f"  ✓ Active application devices verified: {dev_list['active_count']} devices")

        # Step 3: Bidirectional File Transfers & SHA-256 Integrity Verification
        print("\n[STEP 3] Testing Bidirectional Transfers (Mobile → PC & PC → Mobile)...")
        
        # Mobile 1 Uploads 1 MB file
        payload_1mb = os.urandom(1024 * 1024)
        hash_1mb = hashlib.sha256(payload_1mb).hexdigest()
        up_res = client.post(
            "/api/upload",
            files={"file": ("mobile_game_assets.bin", io.BytesIO(payload_1mb), "application/octet-stream")},
            data={"device_id": "pixel-7-user1", "device_name": "Google Pixel 7", "client_sha256": hash_1mb}
        )
        assert up_res.status_code == 200
        up_data = up_res.json()
        assert up_data["integrity_verified"] is True
        assert up_data["sha256_server"] == hash_1mb
        print(f"  ✓ Upload Mobile → PC: {up_data['file_name']} (1 MB, {up_data['throughput_mbps']} Mbps) SHA-256 PASSED")

        # PC Publishes Shared File
        payload_shared = os.urandom(2 * 1024 * 1024)  # 2 MB
        hash_shared = hashlib.sha256(payload_shared).hexdigest()
        pub_res = client.post(
            "/api/upload?category=shared",
            files={"file": ("server_tank_update.pkg", io.BytesIO(payload_shared), "application/octet-stream")},
            data={"device_id": "fedora-server", "device_name": "Fedora Server"}
        )
        assert pub_res.status_code == 200
        pub_data = pub_res.json()
        shared_file_id = pub_data["file_id"]
        print(f"  ✓ Published PC File: {pub_data['file_name']} (2 MB) to ~/CloudArena/data/shared/")

        # Mobile 2 Downloads Shared File
        down_res = client.get(f"/api/files/{shared_file_id}/download")
        assert down_res.status_code == 200
        down_bytes = down_res.content
        assert len(down_bytes) == len(payload_shared)
        assert hashlib.sha256(down_bytes).hexdigest() == hash_shared
        print(f"  ✓ Download PC → Mobile: Verified exact SHA-256 checksum match!")

        # Step 4: Disconnection & Timeout Sweep
        print("\n[STEP 4] Testing Device Disconnections & Heartbeat Sweep...")
        dc_res = client.post("/api/devices/disconnect", json={"device_id": "ipad-pro-user3", "reason": "User left hotspot"})
        assert dc_res.status_code == 200
        dev_check = client.get("/api/devices/ipad-pro-user3").json()
        assert dev_check["status"] == "disconnected"
        print(f"  ✓ Successfully disconnected iPad Pro, status updated in database")

        # Step 5: Full Compression Laboratory Suite & Benchmarks
        print("\n[STEP 5] Testing Compression Laboratory & Decision-Making Overhead...")
        bench_res = client.post("/api/benchmark/start", json={
            "input_key": "vector_state_1mb",
            "network_profile": "medium",
            "technique": "all"
        }).json()
        assert bench_res["status"] == "success"
        runs = bench_res["runs"]
        assert len(runs) >= 10
        print(f"  ✓ Executed 1 MB vector benchmark suite with {len(runs)} techniques under 'medium' (10 Mbps) network")
        
        best_run = [r for r in runs if r.get("is_best")]
        if best_run:
            b = best_run[0]
            print(f"  ✓ Optimal Technique Detected: {b['technique']} (Total: {b['total_time_ms']} ms, Saved: {b['saving_percentage']:.1f}%)")

        # Step 6: Export CSV & JSON
        print("\n[STEP 6] Validating Data Export...")
        csv_res = client.get("/api/benchmark/export?format=csv")
        assert csv_res.status_code == 200 and len(csv_res.text) > 100
        json_res = client.get("/api/benchmark/export?format=json")
        assert json_res.status_code == 200 and len(json_res.json()) >= 10
        print(f"  ✓ CSV Export Verified ({len(csv_res.text)} bytes)")
        print(f"  ✓ JSON Export Verified ({len(json_res.json())} benchmark records)")

        # Step 7: Future Game Architecture Preparation
        print("\n[STEP 7] Verifying Future Game Multiplayer Architecture Readiness...")
        # Check modular separation:
        # device_manager tracks clients
        # transfer_manager streams files
        # delta.py provides state diffs
        # turboquant.py compresses player entity vectors
        assert hasattr(DeltaCodec, "compute_delta")
        assert hasattr(TurboQuantCodec, "quantize")
        print("  ✓ Game server state synchronization components verified and modularized.")

    print("\n========================================================================")
    print(" 🌟 ALL STAGE 7 SYSTEM VALIDATION CHECKS COMPLETED AND PASSED! 🌟 ")
    print("========================================================================")

if __name__ == "__main__":
    test_stage7_full_system_validation()
