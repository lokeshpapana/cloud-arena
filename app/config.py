import os
from pathlib import Path
from typing import Dict, Any

# Base Directory Resolution
# Supports ~/CloudArena/data on Linux/Fedora as requested in the specification,
# with seamless cross-platform fallback to local ./data if ~/CloudArena is not writable.
CLOUDARENA_HOME = Path(os.environ.get("CLOUDARENA_HOME", Path.home() / "CloudArena"))

# Primary data directories
DATA_DIR = CLOUDARENA_HOME / "data"
UPLOADS_DIR = DATA_DIR / "uploads"
SHARED_DIR = DATA_DIR / "shared"
TEMP_DIR = DATA_DIR / "temporary"
RESULTS_DIR = DATA_DIR / "results"
DB_PATH = DATA_DIR / "cloudarena.db"

# Fallback to project-local data directory if user home is not accessible
try:
    for d in [DATA_DIR, UPLOADS_DIR, SHARED_DIR, TEMP_DIR, RESULTS_DIR]:
        d.mkdir(parents=True, exist_ok=True)
except Exception:
    PROJECT_ROOT = Path(__file__).resolve().parent.parent
    DATA_DIR = PROJECT_ROOT / "data"
    UPLOADS_DIR = DATA_DIR / "uploads"
    SHARED_DIR = DATA_DIR / "shared"
    TEMP_DIR = DATA_DIR / "temporary"
    RESULTS_DIR = DATA_DIR / "results"
    DB_PATH = DATA_DIR / "cloudarena.db"
    for d in [DATA_DIR, UPLOADS_DIR, SHARED_DIR, TEMP_DIR, RESULTS_DIR]:
        d.mkdir(parents=True, exist_ok=True)

# Server Configuration
DEFAULT_HOST = "0.0.0.0"
DEFAULT_PORT = int(os.environ.get("PORT", "8080"))

# Heartbeat & Activity Settings (in seconds)
HEARTBEAT_INTERVAL = 3.0
HEARTBEAT_TIMEOUT = 12.0
MAX_UPLOAD_SIZE = 500 * 1024 * 1024  # 500 MB default max upload

# Network Profiles for Controlled Bandwidth & Loss Simulation
NETWORK_PROFILES: Dict[str, Dict[str, Any]] = {
    "unrestricted": {
        "name": "Unrestricted",
        "bandwidth_mbps": 0.0,  # 0 indicates full available speed
        "latency_ms": 0.0,
        "packet_loss_pct": 0.0,
        "description": "Native physical connection throughput"
    },
    "high": {
        "name": "High Speed (20 Mbps)",
        "bandwidth_mbps": 20.0,
        "latency_ms": 10.0,
        "packet_loss_pct": 0.0,
        "description": "Simulated fast Wi-Fi / LTE (20 Mbps)"
    },
    "medium": {
        "name": "Medium Speed (10 Mbps)",
        "bandwidth_mbps": 10.0,
        "latency_ms": 25.0,
        "packet_loss_pct": 0.0,
        "description": "Simulated standard Wi-Fi (10 Mbps)"
    },
    "low": {
        "name": "Low Speed (5 Mbps)",
        "bandwidth_mbps": 5.0,
        "latency_ms": 50.0,
        "packet_loss_pct": 1.0,
        "description": "Simulated degraded 3G / congested Wi-Fi (5 Mbps, 1% loss)"
    },
    "very_low": {
        "name": "Very Low Speed (1 Mbps)",
        "bandwidth_mbps": 1.0,
        "latency_ms": 120.0,
        "packet_loss_pct": 3.0,
        "description": "Simulated edge connection (1 Mbps, 3% loss)"
    }
}
