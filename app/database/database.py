import sqlite3
import threading
from typing import List, Dict, Any, Optional
from datetime import datetime
from app.config import DB_PATH

_local = threading.local()

def get_connection() -> sqlite3.Connection:
    """Returns a thread-local SQLite connection with WAL mode enabled."""
    if not hasattr(_local, "connection") or _local.connection is None:
        conn = sqlite3.connect(str(DB_PATH), check_same_thread=False, timeout=15.0)
        conn.row_factory = sqlite3.Row
        # Enable Write-Ahead Logging for high concurrency and immediate disk persistence
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA busy_timeout=5000;")
        conn.execute("PRAGMA synchronous=NORMAL;")
        _local.connection = conn
    return _local.connection

def init_db():
    """Initializes the database schema if tables do not exist."""
    conn = get_connection()
    with conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS devices (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            ip_address TEXT NOT NULL,
            device_type TEXT NOT NULL,
            status TEXT NOT NULL,
            connected_at TEXT NOT NULL,
            last_heartbeat TEXT NOT NULL,
            last_activity TEXT NOT NULL,
            disconnected_at TEXT,
            bytes_uploaded INTEGER DEFAULT 0,
            bytes_downloaded INTEGER DEFAULT 0,
            user_agent TEXT
        );

        CREATE TABLE IF NOT EXISTS connection_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            device_id TEXT NOT NULL,
            ip_address TEXT NOT NULL,
            event TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            details TEXT
        );

        CREATE TABLE IF NOT EXISTS files (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            size INTEGER NOT NULL,
            path TEXT NOT NULL,
            sha256 TEXT NOT NULL,
            category TEXT NOT NULL,
            uploaded_by TEXT,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS transfers (
            transfer_id TEXT PRIMARY KEY,
            timestamp TEXT NOT NULL,
            source_device_id TEXT,
            source_device_name TEXT,
            dest_device_id TEXT,
            dest_device_name TEXT,
            file_id TEXT,
            file_name TEXT NOT NULL,
            file_size INTEGER NOT NULL,
            direction TEXT NOT NULL,
            start_time REAL NOT NULL,
            completion_time REAL NOT NULL,
            duration_ms REAL NOT NULL,
            throughput_mbps REAL NOT NULL,
            actual_bytes INTEGER NOT NULL,
            status TEXT NOT NULL,
            sha256_original TEXT,
            sha256_received TEXT,
            integrity_verified INTEGER NOT NULL,
            error_message TEXT
        );

        CREATE TABLE IF NOT EXISTS benchmark_runs (
            run_id TEXT PRIMARY KEY,
            timestamp TEXT NOT NULL,
            technique TEXT NOT NULL,
            input_name TEXT NOT NULL,
            original_size INTEGER NOT NULL,
            encoded_size INTEGER NOT NULL,
            compression_ratio REAL NOT NULL,
            decision_time_ms REAL NOT NULL,
            encoding_time_ms REAL NOT NULL,
            transfer_time_ms REAL NOT NULL,
            decoding_time_ms REAL NOT NULL,
            total_time_ms REAL NOT NULL,
            baseline_time_ms REAL NOT NULL,
            time_saved_ms REAL NOT NULL,
            saving_percentage REAL NOT NULL,
            cpu_percent REAL NOT NULL,
            ram_mb REAL NOT NULL,
            reconstruction_error REAL NOT NULL,
            is_lossy INTEGER NOT NULL,
            network_profile TEXT NOT NULL,
            status TEXT NOT NULL,
            verified INTEGER NOT NULL,
            notes TEXT
        );

        CREATE TABLE IF NOT EXISTS baseline_benchmarks (
            run_id TEXT PRIMARY KEY,
            timestamp TEXT NOT NULL,
            direction TEXT NOT NULL,
            filename TEXT NOT NULL,
            target_size_label TEXT NOT NULL,
            original_size_bytes INTEGER NOT NULL,
            transferred_bytes INTEGER NOT NULL,
            transfer_start_iso TEXT NOT NULL,
            transfer_completion_iso TEXT NOT NULL,
            transfer_duration_ms REAL NOT NULL,
            end_to_end_duration_ms REAL NOT NULL,
            throughput_mbs REAL NOT NULL,
            throughput_mbps REAL NOT NULL,
            sha256_source TEXT NOT NULL,
            sha256_dest TEXT NOT NULL,
            integrity_verified INTEGER NOT NULL,
            http_status INTEGER NOT NULL,
            error_details TEXT,
            server_cpu_percent REAL NOT NULL,
            server_ram_mb REAL NOT NULL,
            network_interface TEXT NOT NULL,
            server_ip TEXT NOT NULL,
            server_port INTEGER NOT NULL,
            test_configuration TEXT NOT NULL
        );
        """)

def execute_query(query: str, params: tuple = ()) -> List[Dict[str, Any]]:
    """Executes a read query and returns list of dictionaries."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(query, params)
    rows = cursor.fetchall()
    return [dict(row) for row in rows]

def execute_insert_or_update(query: str, params: tuple = ()) -> int:
    """Executes an insert, update or delete query with automatic transaction commit. Returns rowcount."""
    conn = get_connection()
    with conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        return cursor.rowcount
