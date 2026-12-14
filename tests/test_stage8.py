import os
import sys
import io
import time
import json
import csv
import hashlib
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from fastapi.testclient import TestClient
from app.main import app
from app.database.database import init_db
from app.services.baseline_engine import BaselineEngine, BASELINE_TARGET_SPECS

def sha256_of_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def test_stage8():
    print("==========================================================================")
    print(" 🚀 STARTING STAGE 8: REAL-DEVICE FILE TRANSFER & BASELINE BENCHMARKING 🚀 ")
    print("==========================================================================")
    init_db()

    with TestClient(app) as client:
        # 1. TEST: Required Server & Device Communication Endpoints
        print("\n--- Test 1: Required Server & Device Communication Endpoints ---")
        
        # GET /api/health
        res_health = client.get("/api/health")
        assert res_health.status_code == 200, f"GET /api/health failed: {res_health.text}"
        health_data = res_health.json()
        assert health_data["status"] == "ok"
        print(f"  [OK] GET /api/health: status={health_data['status']}, server_ip={health_data['local_ip']}, port={health_data['port']}")

        # GET /api/system/network
        res_net = client.get("/api/system/network")
        assert res_net.status_code == 200
        net_data = res_net.json()
        assert "local_ip" in net_data and "access_url" in net_data
        print(f"  [OK] GET /api/system/network: access_url={net_data['access_url']}, active_iface={net_data.get('active_interface')}")

        # Device Registration & Lifecycle
        test_dev_id = "stage8-test-android"
        reg_payload = {
            "device_id": test_dev_id,
            "name": "Android Device (Pixel 8)",
            "device_type": "mobile",
            "user_agent": "Mozilla/5.0 (Linux; Android 14; Pixel 8)"
        }
        res_reg = client.post("/api/devices/register", json=reg_payload)
        assert res_reg.status_code == 200
        print(f"  [OK] POST /api/devices/register: {res_reg.json()['message']}")

        # GET /api/devices
        res_devs = client.get("/api/devices")
        assert res_devs.status_code == 200
        assert any(d["id"] == test_dev_id for d in res_devs.json()["active_devices"])
        print(f"  [OK] GET /api/devices: Verified active device {test_dev_id}")

        # POST /api/devices/heartbeat
        res_hb = client.post("/api/devices/heartbeat", json={"device_id": test_dev_id})
        assert res_hb.status_code == 200
        print("  [OK] POST /api/devices/heartbeat: Heartbeat recorded")

        # WebSocket /ws/monitor
        with client.websocket_connect("/ws/monitor?client_id=" + test_dev_id) as ws:
            ws.send_text("ping")
            found_pong = False
            for _ in range(25):
                msg = json.loads(ws.receive_text())
                if msg.get("type") == "pong":
                    found_pong = True
                    break
            assert found_pong, "Did not receive pong from /ws/monitor"
            print("  [OK] GET /ws/monitor: WebSocket connection established, ping/pong confirmed")

        # 2. TEST: Required File Upload Endpoints (Android to PC)
        print("\n--- Test 2: File Upload (POST /api/files/upload & GET /api/files/uploads) ---")
        test_upload_bytes = os.urandom(256 * 1024)  # 256 KB
        upload_sha256 = sha256_of_bytes(test_upload_bytes)

        res_up = client.post(
            "/api/files/upload?category=uploads",
            files={"file": ("android_test_sample.bin", io.BytesIO(test_upload_bytes), "application/octet-stream")},
            data={"device_id": test_dev_id, "device_name": "Pixel 8", "client_sha256": upload_sha256}
        )
        assert res_up.status_code == 200, f"Upload failed: {res_up.text}"
        up_json = res_up.json()
        assert up_json["integrity_verified"] is True
        assert up_json["sha256_server"] == upload_sha256
        uploaded_file_id = up_json["file_id"]
        print(f"  [OK] POST /api/files/upload: Saved {up_json['file_name']} ({up_json['file_size']} B) | Speed: {up_json['throughput_mbps']} Mbps | SHA-256 PASSED")

        # GET /api/files/uploads
        res_up_list = client.get("/api/files/uploads")
        assert res_up_list.status_code == 200
        assert any(f["id"] == uploaded_file_id for f in res_up_list.json())
        print(f"  [OK] GET /api/files/uploads: Verified uploaded file cataloged")

        # GET /api/files/{file_id}
        res_meta = client.get(f"/api/files/{uploaded_file_id}")
        assert res_meta.status_code == 200
        assert res_meta.json()["sha256"] == upload_sha256
        print(f"  [OK] GET /api/files/{{file_id}}: Metadata retrieved for ID {uploaded_file_id}")

        # 3. TEST: Required File Download Endpoints (PC to Android)
        print("\n--- Test 3: File Download (GET /api/files & GET /api/files/{file_id}/download) ---")
        # Publish file to shared directory
        shared_bytes = os.urandom(512 * 1024)
        shared_sha256 = sha256_of_bytes(shared_bytes)
        pub_res = client.post(
            "/api/files/upload?category=shared",
            files={"file": ("pc_published_sample.bin", io.BytesIO(shared_bytes), "application/octet-stream")},
            data={"device_id": "pc-server"}
        )
        assert pub_res.status_code == 200
        shared_id = pub_res.json()["file_id"]

        # GET /api/files
        res_files = client.get("/api/files")
        assert res_files.status_code == 200
        assert any(f["id"] == shared_id for f in res_files.json())
        print(f"  [OK] GET /api/files: Listed published files successfully")

        # GET /api/files/{file_id}/download
        down_start = time.perf_counter()
        res_down = client.get(f"/api/files/{shared_id}/download")
        down_dur_ms = (time.perf_counter() - down_start) * 1000.0
        assert res_down.status_code == 200
        assert len(res_down.content) == len(shared_bytes)
        assert sha256_of_bytes(res_down.content) == shared_sha256
        print(f"  [OK] GET /api/files/{{file_id}}/download: Downloaded {len(res_down.content)} B | Hash matches published source exactly!")

        # 4. TEST: Transfer Monitoring Endpoints
        print("\n--- Test 4: Transfer Monitoring (GET /api/transfers & GET /api/transfers/{transfer_id}) ---")
        res_trans = client.get("/api/transfers")
        assert res_trans.status_code == 200
        trans_list = res_trans.json()
        assert len(trans_list) > 0
        first_tid = trans_list[0]["transfer_id"]
        print(f"  [OK] GET /api/transfers: Found {len(trans_list)} transfer records")

        # GET /api/transfers/{transfer_id}
        res_single_t = client.get(f"/api/transfers/{first_tid}")
        assert res_single_t.status_code == 200
        assert res_single_t.json()["transfer_id"] == first_tid
        print(f"  [OK] GET /api/transfers/{{transfer_id}}: Retrieved record for {first_tid}")

        # 5. TEST: Deterministic Test Files T1..T8 (RAW UNCOMPRESSED)
        print("\n--- Test 5: Deterministic Test Files Generation T1 through T8 ---")
        res_test_files = client.get("/api/benchmark/baseline/files")
        assert res_test_files.status_code == 200
        files_catalog = res_test_files.json()
        assert len(files_catalog) == 8, f"Expected 8 test targets T1..T8, got {len(files_catalog)}"

        expected_sizes = {
            "T1": 100 * 1024,
            "T2": 500 * 1024,
            "T3": 1 * 1024 * 1024,
            "T4": 5 * 1024 * 1024,
            "T5": 10 * 1024 * 1024,
            "T6": 25 * 1024 * 1024,
            "T7": 50 * 1024 * 1024,
            "T8": 100 * 1024 * 1024
        }
        for item in files_catalog:
            lbl = item["label"]
            exp_sz = expected_sizes[lbl]
            assert item["size_bytes"] == exp_sz, f"Size mismatch for {lbl}: expected {exp_sz}, got {item['size_bytes']}"
            assert len(item["sha256"]) == 64, f"Invalid SHA-256 for {lbl}"
            print(f"  [OK] Target {lbl:2s}: {item['name']:36s} | Size: {item['size_formatted']:9s} ({item['size_bytes']:11,d} B) | SHA-256: {item['sha256'][:16]}...")

        # 6. TEST: Baseline Benchmark Execution: 1 Warmup + 5 Measured Runs per Direction
        print("\n--- Test 6: Raw Baseline Benchmark Execution (Warm-up + 5 Measured Runs) ---")
        from app.database.database import execute_insert_or_update
        execute_insert_or_update("DELETE FROM baseline_benchmarks")

        target_to_test = "T1"  # 100 KB
        file_spec = [f for f in files_catalog if f["label"] == target_to_test][0]
        test_sha256 = file_spec["sha256"]
        test_bytes = client.get(f"/api/benchmark/baseline/files/{target_to_test}/download").content

        # Test Download direction: 1 warmup + 5 measured runs
        print(f"  Executing {target_to_test} DOWNLOAD baseline (1 warmup + 5 measured runs)...")
        for i in range(6):
            is_warmup = (i == 0)
            cfg = "warmup" if is_warmup else f"measured_run_{i}"
            t0 = time.perf_counter()
            d_res = client.get(f"/api/benchmark/baseline/files/{target_to_test}/download")
            t_dur_ms = (time.perf_counter() - t0) * 1000.0
            assert d_res.status_code == 200
            assert sha256_of_bytes(d_res.content) == test_sha256

            # Record run
            rec_res = client.post("/api/benchmark/baseline/record", json={
                "direction": "download",
                "filename": file_spec["name"],
                "target_size_label": target_to_test,
                "original_size_bytes": len(d_res.content),
                "transferred_bytes": len(d_res.content),
                "transfer_duration_ms": t_dur_ms,
                "end_to_end_duration_ms": t_dur_ms + 1.0,
                "sha256_source": test_sha256,
                "sha256_dest": test_sha256,
                "integrity_verified": True,
                "http_status": 200,
                "test_configuration": cfg
            })
            assert rec_res.status_code == 200
            rec_data = rec_res.json()
            if is_warmup:
                print(f"    [Warm-up] {target_to_test} Download: {t_dur_ms:.2f} ms")
            else:
                mbs = (len(d_res.content) / (1024*1024)) / (t_dur_ms / 1000.0)
                print(f"    [Run {i}/5] {target_to_test} Download: {t_dur_ms:.2f} ms | Throughput: {mbs:.2f} MB/s | Verified: True")

        # Test Upload direction: 1 warmup + 5 measured runs
        print(f"  Executing {target_to_test} UPLOAD baseline (1 warmup + 5 measured runs)...")
        for i in range(6):
            is_warmup = (i == 0)
            cfg = "warmup" if is_warmup else f"measured_run_{i}"
            t0 = time.perf_counter()
            u_res = client.post(
                "/api/files/upload?category=uploads",
                files={"file": (f"baseline_up_{target_to_test}_{i}.bin", io.BytesIO(test_bytes), "application/octet-stream")},
                data={"client_sha256": test_sha256}
            )
            t_dur_ms = (time.perf_counter() - t0) * 1000.0
            assert u_res.status_code == 200
            u_json = u_res.json()
            assert u_json["integrity_verified"] is True

            # Record run
            rec_res = client.post("/api/benchmark/baseline/record", json={
                "direction": "upload",
                "filename": f"baseline_up_{target_to_test}_{i}.bin",
                "target_size_label": target_to_test,
                "original_size_bytes": len(test_bytes),
                "transferred_bytes": len(test_bytes),
                "transfer_duration_ms": t_dur_ms,
                "end_to_end_duration_ms": t_dur_ms + 1.5,
                "sha256_source": test_sha256,
                "sha256_dest": u_json["sha256_server"],
                "integrity_verified": True,
                "http_status": 200,
                "test_configuration": cfg
            })
            assert rec_res.status_code == 200
            if is_warmup:
                print(f"    [Warm-up] {target_to_test} Upload: {t_dur_ms:.2f} ms")
            else:
                mbs = (len(test_bytes) / (1024*1024)) / (t_dur_ms / 1000.0)
                print(f"    [Run {i}/5] {target_to_test} Upload: {t_dur_ms:.2f} ms | Throughput: {mbs:.2f} MB/s | Verified: True")

        # 7. TEST: Summary Statistics Calculation
        print("\n--- Test 7: Summary Statistics Calculation (Mean, Median, Min, Max, Throughput) ---")
        res_baseline = client.get("/api/benchmark/baseline")
        assert res_baseline.status_code == 200
        base_data = res_baseline.json()
        summary = base_data["summary"]
        
        up_stat_t1 = summary["upload_stats"]["T1"]
        down_stat_t1 = summary["download_stats"]["T1"]

        assert up_stat_t1["runs_count"] == 5, f"Expected 5 measured upload runs, got {up_stat_t1['runs_count']}"
        assert down_stat_t1["runs_count"] == 5, f"Expected 5 measured download runs, got {down_stat_t1['runs_count']}"
        assert up_stat_t1["status"] == "COMPLETED"
        assert down_stat_t1["status"] == "COMPLETED"

        print("  RAW BASELINE SUMMARY TABLE FOR T1 (100 KB):")
        print("  | Direction | Runs | Mean (ms) | Median (ms) | Min (ms) | Max (ms) | Mean (MB/s) | Mean (Mbps) | Integrity |")
        print("  |-----------|------|-----------|-------------|----------|----------|-------------|-------------|-----------|")
        print(f"  | UPLOAD    | {up_stat_t1['runs_count']:4d} | {up_stat_t1['mean_duration_ms']:9.2f} | {up_stat_t1['median_duration_ms']:11.2f} | {up_stat_t1['min_duration_ms']:8.2f} | {up_stat_t1['max_duration_ms']:8.2f} | {up_stat_t1['mean_throughput_mbs']:11.2f} | {up_stat_t1['mean_throughput_mbps']:11.2f} | {up_stat_t1['integrity_pass_rate']:9s} |")
        print(f"  | DOWNLOAD  | {down_stat_t1['runs_count']:4d} | {down_stat_t1['mean_duration_ms']:9.2f} | {down_stat_t1['median_duration_ms']:11.2f} | {down_stat_t1['min_duration_ms']:8.2f} | {down_stat_t1['max_duration_ms']:8.2f} | {down_stat_t1['mean_throughput_mbs']:11.2f} | {down_stat_t1['mean_throughput_mbps']:11.2f} | {down_stat_t1['integrity_pass_rate']:9s} |")

        # 8. TEST: CSV and JSON Export
        print("\n--- Test 8: CSV and JSON Export Endpoints ---")
        res_csv = client.get("/api/benchmark/baseline/export?format=csv")
        assert res_csv.status_code == 200
        assert "text/csv" in res_csv.headers["content-type"]
        csv_rows = list(csv.reader(io.StringIO(res_csv.text)))
        assert len(csv_rows) >= 13  # Header + at least 12 runs (2 warmups + 10 measured)
        print(f"  [OK] GET /api/benchmark/baseline/export?format=csv: Exported {len(csv_rows)} rows")

        res_json = client.get("/api/benchmark/baseline/export?format=json")
        assert res_json.status_code == 200
        json_obj = res_json.json()
        assert "summary_statistics" in json_obj and "runs" in json_obj
        assert len(json_obj["runs"]) >= 12
        print(f"  [OK] GET /api/benchmark/baseline/export?format=json: Exported {len(json_obj['runs'])} runs")

        # 9. TEST: Safe Error Handling for Invalid IDs
        print("\n--- Test 9: Safe Error Handling for Invalid IDs ---")
        res_bad_file = client.get("/api/files/nonexistent-file-id")
        assert res_bad_file.status_code == 404
        res_bad_target = client.get("/api/benchmark/baseline/files/T999/download")
        assert res_bad_target.status_code == 404
        res_bad_run = client.get("/api/benchmark/baseline/nonexistent-run-id")
        assert res_bad_run.status_code == 404
        print("  [OK] All invalid resource requests correctly rejected with 404")

        # Disconnect test device
        client.post("/api/devices/disconnect", json={"device_id": test_dev_id})

    print("\n==========================================================================")
    print(" 🌟 ALL STAGE 8 TESTS COMPLETED AND VERIFIED SUCCESSFULLY! 🌟 ")
    print("==========================================================================")

if __name__ == "__main__":
    test_stage8()
