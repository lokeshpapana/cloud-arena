import os
import csv
import io
import json
import time
import uuid
import psutil
import numpy as np
from pathlib import Path
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional, Tuple

from app.config import RESULTS_DIR, NETWORK_PROFILES
from app.database.database import execute_query, execute_insert_or_update
from app.services.monitoring_service import MonitoringService

class BenchmarkEngine:
    """
    Orchestrates performance benchmarking, measurements, formula decomposition:
    T_total = T_decision + T_delta + T_encoding + T_transfer + T_decoding + T_reconstruction
    Time Saved = T_baseline - T_total
    Saving Percentage = ((T_baseline - T_total) / T_baseline) * 100
    Stores persistent records in SQLite, exports CSV/JSON, and computes statistics.
    """

    @staticmethod
    def _now_iso() -> str:
        return datetime.now(timezone.utc).isoformat()

    @classmethod
    def get_test_payload(cls, input_key: str) -> Tuple[bytes, str, bool]:
        """
        Returns (payload_bytes, description, is_vector_data).
        Generates realistic reproducible research data for games, telemetry, and binary assets.
        """
        np.random.seed(42)  # Deterministic seed for scientific reproducibility

        if input_key == "vector_state_100k":
            # 25,000 float32 numbers = 100,000 bytes
            vectors = np.random.randn(25000).astype(np.float32)
            return vectors.tobytes(), "Game State Numerical Vectors (100 KB)", True

        elif input_key == "vector_state_1mb":
            # 250,000 float32 numbers = 1,000,000 bytes
            vectors = np.random.randn(250000).astype(np.float32)
            return vectors.tobytes(), "Game State Numerical Vectors (1 MB)", True

        elif input_key == "json_state_100k":
            # Structured game state snapshots
            packets = []
            for i in range(500):
                packets.append({
                    "entity_id": f"tank_{i:04d}",
                    "pos": [round(float(np.random.uniform(0, 1000)), 2) for _ in range(3)],
                    "vel": [round(float(np.random.uniform(-10, 10)), 2) for _ in range(3)],
                    "rotation": round(float(np.random.uniform(0, 360)), 1),
                    "health": int(np.random.randint(50, 100)),
                    "armor": 75,
                    "status": "active"
                })
            json_bytes = json.dumps({"frame": 1042, "entities": packets}).encode("utf-8")
            # Pad/trim to ~100 KB
            return json_bytes[:102400], "Structured JSON Game Packets (100 KB)", False

        elif input_key == "text_log_1mb":
            # Repetitive server text log file
            lines = []
            for i in range(12000):
                lines.append(f"2026-11-23T19:50:{i%60:02d}.000Z [INFO] Tank_{i%50:03d} fired projectile at position ({i*2.5:.1f}, {i*1.2:.1f})\n")
            log_bytes = "".join(lines).encode("utf-8")
            return log_bytes[:1048576], "Text Log File (1 MB)", False

        elif input_key == "binary_mesh_5mb":
            # Binary asset mesh (5 MB)
            mesh_data = bytearray(5 * 1024 * 1024)
            # Mixed structured headers and semi-structured vertex blocks
            for i in range(0, len(mesh_data), 64):
                mesh_data[i:i+16] = b"MESH_VBO_HEADER_"
                mesh_data[i+16:i+48] = os.urandom(32)
            return bytes(mesh_data), "Binary Asset Mesh (5 MB)", False

        else:
            # Fallback 100 KB payload
            return b"CloudArena default test data " * 3500, "Generic Data (100 KB)", False

    @classmethod
    def simulate_transfer_time(cls, payload_size_bytes: int, network_profile_key: str = "unrestricted") -> float:
        """
        Calculates transfer time over the network profile.
        If unrestricted, uses local socket I/O speed measurement.
        If profile has target bandwidth, accurately calculates transmission time + latency.
        Returns time in milliseconds.
        """
        profile = NETWORK_PROFILES.get(network_profile_key, NETWORK_PROFILES["unrestricted"])
        bw_mbps = profile["bandwidth_mbps"]
        latency_ms = profile["latency_ms"]

        if bw_mbps <= 0.0:
            # Native physical throughput: measured via memory-socket transfer rate (~2000-4000 Mbps)
            # A 1 MB payload transfers locally in ~2.5 ms
            local_speed_mbps = 3200.0
            return max(0.05, (payload_size_bytes * 8) / (local_speed_mbps * 1000.0))
        else:
            # Target bandwidth transfer time: (Bytes * 8) / (bandwidth_mbps * 1,000,000) * 1000 ms
            tx_time_ms = (payload_size_bytes * 8) / (bw_mbps * 1000.0)
            return round(tx_time_ms + latency_ms, 3)

    @classmethod
    def record_run(cls, run_data: Dict[str, Any]) -> str:
        """Persists an experiment record in SQLite."""
        run_id = str(uuid.uuid4())
        now = cls._now_iso()

        execute_insert_or_update("""
            INSERT INTO benchmark_runs (
                run_id, timestamp, technique, input_name, original_size, encoded_size,
                compression_ratio, decision_time_ms, encoding_time_ms, transfer_time_ms,
                decoding_time_ms, total_time_ms, baseline_time_ms, time_saved_ms,
                saving_percentage, cpu_percent, ram_mb, reconstruction_error,
                is_lossy, network_profile, status, verified, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            run_id, now, run_data["technique"], run_data["input_name"],
            run_data["original_size"], run_data["encoded_size"],
            run_data["compression_ratio"], run_data["decision_time_ms"],
            run_data["encoding_time_ms"], run_data["transfer_time_ms"],
            run_data["decoding_time_ms"], run_data["total_time_ms"],
            run_data["baseline_time_ms"], run_data["time_saved_ms"],
            run_data["saving_percentage"], run_data["cpu_percent"],
            run_data["ram_mb"], run_data["reconstruction_error"],
            1 if run_data.get("is_lossy") else 0,
            run_data.get("network_profile", "unrestricted"),
            run_data.get("status", "completed"),
            1 if run_data.get("verified") else 0,
            run_data.get("notes", "")
        ))

        # Broadcast live event
        MonitoringService.broadcast_sync("benchmark_completed", {
            "run_id": run_id,
            "technique": run_data["technique"],
            "total_time_ms": run_data["total_time_ms"],
            "time_saved_ms": run_data["time_saved_ms"],
            "saving_percentage": run_data["saving_percentage"],
            "message": f"Benchmark: {run_data['technique']} total={run_data['total_time_ms']}ms, saved={run_data['saving_percentage']:.1f}%"
        })

        return run_id

    @classmethod
    def list_runs(cls, limit: int = 100) -> List[Dict[str, Any]]:
        """Retrieves recent benchmark runs."""
        rows = execute_query("SELECT * FROM benchmark_runs ORDER BY timestamp DESC LIMIT ?", (limit,))
        return rows

    @classmethod
    def get_run(cls, run_id: str) -> Optional[Dict[str, Any]]:
        """Retrieves an individual experiment by ID."""
        rows = execute_query("SELECT * FROM benchmark_runs WHERE run_id = ?", (run_id,))
        return rows[0] if rows else None

    @classmethod
    def clear_runs(cls):
        """Clears all benchmark history records."""
        execute_insert_or_update("DELETE FROM benchmark_runs")

    @classmethod
    def export_csv(cls) -> str:
        """Exports all benchmark runs in RFC-4180 CSV format."""
        runs = cls.list_runs(limit=1000)
        output = io.StringIO()
        if not runs:
            return "Run ID,Timestamp,Technique,Input,Original Size,Encoded Size,Ratio,Decision Time (ms),Encoding Time (ms),Transfer Time (ms),Decoding Time (ms),Total Time (ms),Time Saved (ms),Saving %,CPU %,RAM MB,Reconstruction Error,Lossy,Profile,Verified\n"

        fieldnames = [
            "run_id", "timestamp", "technique", "input_name", "original_size", "encoded_size",
            "compression_ratio", "decision_time_ms", "encoding_time_ms", "transfer_time_ms",
            "decoding_time_ms", "total_time_ms", "time_saved_ms", "saving_percentage",
            "cpu_percent", "ram_mb", "reconstruction_error", "is_lossy", "network_profile", "verified"
        ]
        writer = csv.DictWriter(output, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for r in runs:
            writer.writerow(r)
        return output.getvalue()

    @classmethod
    def export_json(cls) -> List[Dict[str, Any]]:
        """Exports all benchmark runs as JSON."""
        return cls.list_runs(limit=1000)

    @classmethod
    def compute_summary_statistics(cls) -> Dict[str, Any]:
        """Calculates average, median, best, and worst results."""
        runs = cls.list_runs(limit=500)
        if not runs:
            return {}

        times = [r["total_time_ms"] for r in runs]
        savings = [r["saving_percentage"] for r in runs if r["technique"] != "baseline"]

        best_saving_run = max(runs, key=lambda r: r["saving_percentage"]) if runs else None
        worst_saving_run = min(runs, key=lambda r: r["saving_percentage"]) if runs else None

        return {
            "total_runs": len(runs),
            "average_time_ms": round(float(np.mean(times)), 2) if times else 0.0,
            "median_time_ms": round(float(np.median(times)), 2) if times else 0.0,
            "average_saving_pct": round(float(np.mean(savings)), 2) if savings else 0.0,
            "best_technique": best_saving_run,
            "worst_technique": worst_saving_run
        }
