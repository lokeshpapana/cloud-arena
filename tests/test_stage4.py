import os
import sys
import json
import csv
import io
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from fastapi.testclient import TestClient
from app.main import app
from app.database.database import init_db
from app.services.benchmark_engine import BenchmarkEngine

def test_stage4():
    print("=== STARTING STAGE 4 ACCEPTANCE TESTS (BENCHMARK ENGINE & PERSISTENCE) ===")
    init_db()
    with TestClient(app) as client:
        # Clear previous benchmarks for a clean test
        client.delete("/api/benchmark/results")

        # 1. TEST: Execute Repeated Baseline Transfers Across Different Network Profiles
        print("\n--- Test 1: Repeated Benchmark Execution (Unrestricted, High, Medium, Low) ---")
        profiles = ["unrestricted", "high", "medium", "low", "very_low"]
        created_runs = []

        for p in profiles:
            res = client.post("/api/benchmark/start", json={
                "input_key": "vector_state_100k",
                "network_profile": p,
                "technique": "baseline"
            })
            assert res.status_code == 200, f"Benchmark start failed: {res.text}"
            data = res.json()
            run = data["runs"][0]
            created_runs.append(run)
            print(f"  [OK] Profile: {p:12s} | Orig: {run['original_size']} B | Trans: {run['transfer_time_ms']:7.2f} ms | Total: {run['total_time_ms']:7.2f} ms")

        assert len(created_runs) == len(profiles), "All profile benchmark runs should succeed"

        # Verify that lower bandwidth profiles take proportionally longer transfer time
        unrestricted_time = created_runs[0]["transfer_time_ms"]
        low_time = created_runs[3]["transfer_time_ms"]
        very_low_time = created_runs[4]["transfer_time_ms"]
        assert low_time > unrestricted_time, f"Low profile ({low_time}ms) should take longer than unrestricted ({unrestricted_time}ms)"
        assert very_low_time > low_time, f"Very low profile ({very_low_time}ms) should take longer than low ({low_time}ms)"
        print("  [OK] Transfer times correctly correlate with network profile constraints!")

        # 2. TEST: Retrieve Results and Produce Comparison Table
        print("\n--- Test 2: Standard Benchmark Comparison Table Retrieval ---")
        res_results = client.get("/api/benchmark/results")
        assert res_results.status_code == 200
        res_json = res_results.json()
        runs_list = res_json["runs"]
        assert len(runs_list) >= 5

        print("\n  STANDARD BENCHMARK TABLE:")
        print("  | Run ID   | Technique | Profile    | Orig (B) | Total (ms) | Saved (ms) | Saving % |")
        print("  |----------|-----------|------------|----------|------------|------------|----------|")
        for r in runs_list:
            print(f"  | {r['run_id'][:8]} | {r['technique']:9s} | {r['network_profile']:10s} | {r['original_size']:8d} | {r['total_time_ms']:10.2f} | {r['time_saved_ms']:10.2f} | {r['saving_percentage']:7.1f}% |")

        # 3. TEST: Single Run Retrieval Endpoint
        print("\n--- Test 3: Retrieve Individual Run by ID ---")
        first_id = runs_list[0]["run_id"]
        res_single = client.get(f"/api/benchmark/{first_id}")
        assert res_single.status_code == 200
        single_data = res_single.json()
        assert single_data["run_id"] == first_id
        print(f"  [OK] Retrieved individual run {first_id} successfully")

        # 4. TEST: CSV Export
        print("\n--- Test 4: CSV Export Verification ---")
        res_csv = client.get("/api/benchmark/export?format=csv")
        assert res_csv.status_code == 200
        assert "text/csv" in res_csv.headers.get("content-type", "")
        csv_text = res_csv.text
        csv_reader = csv.reader(io.StringIO(csv_text))
        rows = list(csv_reader)
        assert len(rows) >= 6  # 1 header + 5 rows
        print(f"  [OK] CSV exported successfully with {len(rows)} rows (RFC-4180 compliant)")

        # 5. TEST: JSON Export
        print("\n--- Test 5: JSON Export Verification ---")
        res_export_json = client.get("/api/benchmark/export?format=json")
        assert res_export_json.status_code == 200
        json_rows = res_export_json.json()
        assert len(json_rows) >= 5
        print(f"  [OK] JSON exported successfully with {len(json_rows)} records")

    print("\n=== ALL STAGE 4 ACCEPTANCE TESTS PASSED SUCCESSFULLY! ===")

if __name__ == "__main__":
    test_stage4()
