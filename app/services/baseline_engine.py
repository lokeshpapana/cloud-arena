import os
import io
import csv
import json
import time
import uuid
import hashlib
import psutil
import numpy as np
from pathlib import Path
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional, Tuple

from app.config import DATA_DIR, DEFAULT_PORT
from app.database.database import execute_query, execute_insert_or_update
from app.services.network_monitor import get_local_ip, get_active_interface

BASELINE_FILES_DIR = DATA_DIR / "baseline_test_files"
BASELINE_FILES_DIR.mkdir(parents=True, exist_ok=True)

# Specification target sizes T1 through T8
BASELINE_TARGET_SPECS = [
    {"label": "T1", "name": "cloudarena_baseline_T1_100KB.bin", "size": 100 * 1024, "desc": "100 KB Raw Data"},
    {"label": "T2", "name": "cloudarena_baseline_T2_500KB.bin", "size": 500 * 1024, "desc": "500 KB Raw Data"},
    {"label": "T3", "name": "cloudarena_baseline_T3_1MB.bin", "size": 1 * 1024 * 1024, "desc": "1 MB Raw Data"},
    {"label": "T4", "name": "cloudarena_baseline_T4_5MB.bin", "size": 5 * 1024 * 1024, "desc": "5 MB Raw Data"},
    {"label": "T5", "name": "cloudarena_baseline_T5_10MB.bin", "size": 10 * 1024 * 1024, "desc": "10 MB Raw Data"},
    {"label": "T6", "name": "cloudarena_baseline_T6_25MB.bin", "size": 25 * 1024 * 1024, "desc": "25 MB Raw Data"},
    {"label": "T7", "name": "cloudarena_baseline_T7_50MB.bin", "size": 50 * 1024 * 1024, "desc": "50 MB Raw Data"},
    {"label": "T8", "name": "cloudarena_baseline_T8_100MB.bin", "size": 100 * 1024 * 1024, "desc": "100 MB Raw Data"}
]

class BaselineEngine:
    """
    Manages genuine uncompressed raw network baseline experiments.
    - Generates and validates deterministic test files (T1..T8)
    - Records every individual warm-up and measured run with nanosecond-resolution timing
    - Computes real throughput (MB/s and Mbps) and SHA-256 verification
    - Calculates summary statistics (mean, median, min, max, throughput)
    - Exports RFC-4180 CSV and JSON documentation
    """

    @staticmethod
    def _now_iso() -> str:
        return datetime.now(timezone.utc).isoformat()

    @classmethod
    def ensure_test_file(cls, spec: Dict[str, Any]) -> Tuple[Path, str]:
        """
        Generates or verifies deterministic test file on disk.
        Returns: (file_path, sha256_hash)
        """
        file_path = BASELINE_FILES_DIR / spec["name"]
        target_size = spec["size"]

        # Check if already exists with correct size
        if file_path.exists() and file_path.stat().st_size == target_size:
            hasher = hashlib.sha256()
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(65536), b""):
                    hasher.update(chunk)
            return file_path, hasher.hexdigest()

        # Deterministically generate using chunked seeded pattern
        hasher = hashlib.sha256()
        chunk_size = 128 * 1024
        pattern_base = f"CLOUDARENA_RAW_BASELINE_{spec['label']}_".encode("ascii")
        # Build deterministic 128 KB chunk
        chunk = bytearray(chunk_size)
        for i in range(0, chunk_size, len(pattern_base) + 4):
            chunk[i:i+len(pattern_base)] = pattern_base
            chunk[i+len(pattern_base):i+len(pattern_base)+4] = (i & 0xFFFF).to_bytes(4, "big")
        chunk_bytes = bytes(chunk)

        bytes_written = 0
        with open(file_path, "wb") as f:
            while bytes_written < target_size:
                to_write = min(chunk_size, target_size - bytes_written)
                f.write(chunk_bytes[:to_write])
                hasher.update(chunk_bytes[:to_write])
                bytes_written += to_write

        return file_path, hasher.hexdigest()

    @classmethod
    def list_baseline_files(cls) -> List[Dict[str, Any]]:
        """Lists metadata and precalculated SHA-256 for all T1..T8 files."""
        results = []
        for spec in BASELINE_TARGET_SPECS:
            p, h = cls.ensure_test_file(spec)
            results.append({
                "label": spec["label"],
                "name": spec["name"],
                "size_bytes": spec["size"],
                "size_formatted": f"{spec['size'] / (1024*1024):.2f} MB" if spec["size"] >= 1024*1024 else f"{spec['size'] / 1024:.0f} KB",
                "sha256": h,
                "path": str(p)
            })
        return results

    @classmethod
    def get_test_file_by_label(cls, label: str) -> Optional[Dict[str, Any]]:
        """Retrieves test file specification and path by label (e.g. T1..T8)."""
        label_upper = label.upper()
        for spec in BASELINE_TARGET_SPECS:
            if spec["label"] == label_upper:
                p, h = cls.ensure_test_file(spec)
                return {
                    "label": spec["label"],
                    "name": spec["name"],
                    "size_bytes": spec["size"],
                    "sha256": h,
                    "path": str(p)
                }
        return None

    @classmethod
    def record_run(cls, data: Dict[str, Any]) -> str:
        """Persists an individual baseline transfer record into SQLite."""
        run_id = data.get("run_id") or str(uuid.uuid4())
        now = cls._now_iso()

        # Capture server CPU and RAM metrics
        cpu = psutil.cpu_percent(interval=None)
        ram = round(psutil.Process().memory_info().rss / (1024 * 1024), 1)
        local_ip = get_local_ip()
        active_iface = get_active_interface(local_ip) or "auto"

        # Calculate throughput in MB/s and Mbps:
        # Throughput (MB/s) = (Bytes / 1,048,576) / (duration_ms / 1000)
        # Throughput (Mbps) = (Bytes * 8) / (duration_ms * 1000)
        duration_ms = max(0.01, float(data["transfer_duration_ms"]))
        bytes_trans = int(data["transferred_bytes"])
        throughput_mbs = round((bytes_trans / (1024.0 * 1024.0)) / (duration_ms / 1000.0), 3)
        throughput_mbps = round((bytes_trans * 8.0) / (duration_ms * 1000.0), 2)

        execute_insert_or_update("""
            INSERT INTO baseline_benchmarks (
                run_id, timestamp, direction, filename, target_size_label,
                original_size_bytes, transferred_bytes, transfer_start_iso,
                transfer_completion_iso, transfer_duration_ms, end_to_end_duration_ms,
                throughput_mbs, throughput_mbps, sha256_source, sha256_dest,
                integrity_verified, http_status, error_details, server_cpu_percent,
                server_ram_mb, network_interface, server_ip, server_port,
                test_configuration
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            run_id,
            data.get("timestamp") or now,
            data["direction"],
            data["filename"],
            data.get("target_size_label") or "CUSTOM",
            int(data["original_size_bytes"]),
            bytes_trans,
            data.get("transfer_start_iso") or now,
            data.get("transfer_completion_iso") or now,
            duration_ms,
            float(data.get("end_to_end_duration_ms") or duration_ms),
            throughput_mbs,
            throughput_mbps,
            data.get("sha256_source") or "",
            data.get("sha256_dest") or "",
            1 if data.get("integrity_verified") else 0,
            int(data.get("http_status") or 200),
            data.get("error_details", None),
            cpu,
            ram,
            data.get("network_interface") or active_iface,
            data.get("server_ip") or local_ip,
            int(data.get("server_port") or DEFAULT_PORT),
            data.get("test_configuration") or "measured"
        ))

        return run_id

    @classmethod
    def list_runs(cls, direction: Optional[str] = None, limit: int = 500) -> List[Dict[str, Any]]:
        """Retrieves all baseline runs, optionally filtered by direction."""
        if direction:
            rows = execute_query(
                "SELECT * FROM baseline_benchmarks WHERE direction = ? ORDER BY timestamp DESC LIMIT ?",
                (direction, limit)
            )
        else:
            rows = execute_query(
                "SELECT * FROM baseline_benchmarks ORDER BY timestamp DESC LIMIT ?",
                (limit,)
            )
        return rows

    @classmethod
    def get_run(cls, run_id: str) -> Optional[Dict[str, Any]]:
        """Retrieves details of an individual run."""
        rows = execute_query("SELECT * FROM baseline_benchmarks WHERE run_id = ?", (run_id,))
        return rows[0] if rows else None

    @classmethod
    def compute_summary_statistics(cls) -> Dict[str, Any]:
        """
        Computes mean, median, min, max duration, and mean throughput (MB/s)
        separately for upload and download across each target size (T1..T8).
        """
        all_runs = cls.list_runs(limit=1000)
        # Exclude warmup runs from measurement statistics
        measured_runs = [r for r in all_runs if not r.get("test_configuration", "").startswith("warmup")]

        summary = {
            "total_runs_count": len(all_runs),
            "measured_runs_count": len(measured_runs),
            "upload_stats": {},
            "download_stats": {}
        }

        for direction in ["upload", "download"]:
            dir_runs = [r for r in measured_runs if r["direction"] == direction]
            stats_by_size = {}

            for spec in BASELINE_TARGET_SPECS:
                lbl = spec["label"]
                size_runs = [r for r in dir_runs if r.get("target_size_label") == lbl]
                if not size_runs:
                    stats_by_size[lbl] = {
                        "size_label": lbl,
                        "desc": spec["desc"],
                        "size_bytes": spec["size"],
                        "runs_count": 0,
                        "status": "NOT TESTED"
                    }
                    continue

                durations = [r["transfer_duration_ms"] for r in size_runs]
                throughputs_mbs = [r["throughput_mbs"] for r in size_runs]
                verified_count = sum(1 for r in size_runs if r["integrity_verified"] == 1)

                stats_by_size[lbl] = {
                    "size_label": lbl,
                    "desc": spec["desc"],
                    "size_bytes": spec["size"],
                    "runs_count": len(size_runs),
                    "mean_duration_ms": round(float(np.mean(durations)), 2),
                    "median_duration_ms": round(float(np.median(durations)), 2),
                    "min_duration_ms": round(float(np.min(durations)), 2),
                    "max_duration_ms": round(float(np.max(durations)), 2),
                    "mean_throughput_mbs": round(float(np.mean(throughputs_mbs)), 3),
                    "mean_throughput_mbps": round(float(np.mean([r["throughput_mbps"] for r in size_runs])), 2),
                    "integrity_pass_rate": f"{(verified_count / len(size_runs)) * 100:.1f}%",
                    "status": "COMPLETED" if len(size_runs) >= 5 else f"PARTIAL ({len(size_runs)}/5)"
                }

            if direction == "upload":
                summary["upload_stats"] = stats_by_size
            else:
                summary["download_stats"] = stats_by_size

        return summary

    @classmethod
    def export_csv(cls) -> str:
        """Exports baseline runs as RFC-4180 CSV."""
        runs = cls.list_runs(limit=2000)
        output = io.StringIO()
        fieldnames = [
            "run_id", "timestamp", "direction", "filename", "target_size_label",
            "original_size_bytes", "transferred_bytes", "transfer_start_iso",
            "transfer_completion_iso", "transfer_duration_ms", "end_to_end_duration_ms",
            "throughput_mbs", "throughput_mbps", "sha256_source", "sha256_dest",
            "integrity_verified", "http_status", "error_details", "server_cpu_percent",
            "server_ram_mb", "network_interface", "server_ip", "server_port",
            "test_configuration"
        ]
        writer = csv.DictWriter(output, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for r in runs:
            writer.writerow(r)
        return output.getvalue()

    @classmethod
    def export_json(cls) -> Dict[str, Any]:
        """Exports baseline runs and summary statistics as JSON."""
        return {
            "summary_statistics": cls.compute_summary_statistics(),
            "runs": cls.list_runs(limit=2000)
        }
