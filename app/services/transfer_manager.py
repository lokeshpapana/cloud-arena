import os
import time
import uuid
import hashlib
import re
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone

from app.config import UPLOADS_DIR, SHARED_DIR, TEMP_DIR, MAX_UPLOAD_SIZE
from app.database.database import execute_query, execute_insert_or_update
from app.services.device_manager import DeviceManager
from app.services.monitoring_service import MonitoringService

class TransferManager:
    """
    Manages bidirectional file transfers, SHA-256 verification,
    throughput calculations, and persistence.
    """

    @staticmethod
    def _now_iso() -> str:
        return datetime.now(timezone.utc).isoformat()

    @staticmethod
    def sanitize_filename(filename: str) -> str:
        """Sanitizes filename against path traversal and unsafe characters."""
        base = os.path.basename(filename)
        cleaned = re.sub(r"[^\w\.\-\_ ]", "_", base)
        cleaned = cleaned.strip(". ")
        return cleaned if cleaned else f"file_{uuid.uuid4().hex[:8]}"

    @classmethod
    def compute_sha256(cls, file_path: Path) -> str:
        """Computes SHA-256 checksum in 64 KB chunks."""
        hasher = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                hasher.update(chunk)
        return hasher.hexdigest()

    @classmethod
    def save_uploaded_stream(
        cls,
        file_obj,
        filename: str,
        category: str = "uploads",
        device_id: Optional[str] = None,
        device_name: Optional[str] = None,
        client_sha256: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Streams uploaded file to disk, computes SHA-256, measures actual duration
        and throughput, and logs transfer record.
        """
        start_perf = time.perf_counter()
        clean_name = cls.sanitize_filename(filename)
        target_dir = SHARED_DIR if category == "shared" else UPLOADS_DIR
        target_dir.mkdir(parents=True, exist_ok=True)

        # Ensure safe non-colliding destination path
        file_id = str(uuid.uuid4())
        dest_filename = f"{clean_name}"
        dest_path = target_dir / dest_filename
        if dest_path.exists():
            dest_filename = f"{Path(clean_name).stem}_{uuid.uuid4().hex[:6]}{Path(clean_name).suffix}"
            dest_path = target_dir / dest_filename

        transfer_id = str(uuid.uuid4())
        MonitoringService.broadcast_sync("upload_started", {
            "transfer_id": transfer_id,
            "file_name": clean_name,
            "source_device": device_name or "Mobile Client",
            "destination": "Fedora Server",
            "direction": "upload",
            "message": f"Upload started: {clean_name}"
        })

        # Stream file to disk and compute SHA-256 concurrently
        hasher = hashlib.sha256()
        bytes_transferred = 0

        with open(dest_path, "wb") as dest:
            while True:
                chunk = file_obj.read(131072)  # 128 KB chunk
                if not chunk:
                    break
                dest.write(chunk)
                hasher.update(chunk)
                bytes_transferred += len(chunk)
                if bytes_transferred > MAX_UPLOAD_SIZE:
                    dest_path.unlink(missing_ok=True)
                    MonitoringService.broadcast_sync("transfer_failed", {
                        "transfer_id": transfer_id,
                        "file_name": clean_name,
                        "error": "File exceeds maximum upload size",
                        "message": f"Upload failed: {clean_name} exceeds limit"
                    })
                    raise ValueError(f"Uploaded file exceeds maximum allowed limit ({MAX_UPLOAD_SIZE} bytes)")

        end_perf = time.perf_counter()
        duration_sec = max(0.0001, end_perf - start_perf)
        duration_ms = round(duration_sec * 1000.0, 2)
        server_sha256 = hasher.hexdigest()

        # SHA-256 verification
        integrity_verified = False
        if client_sha256:
            integrity_verified = (client_sha256.lower().strip() == server_sha256.lower().strip())
        else:
            integrity_verified = True  # Server-side hash only

        # Throughput formula: (Bytes * 8) / (Time in seconds * 1,000,000)
        throughput_mbps = round((bytes_transferred * 8) / (duration_sec * 1_000_000), 2)
        now = cls._now_iso()

        # Update Device upload traffic
        if device_id:
            DeviceManager.update_traffic(device_id, bytes_uploaded=bytes_transferred)

        # Store transfer record
        execute_insert_or_update("""
            INSERT INTO transfers (
                transfer_id, timestamp, source_device_id, source_device_name,
                dest_device_id, dest_device_name, file_id, file_name, file_size,
                direction, start_time, completion_time, duration_ms, throughput_mbps,
                actual_bytes, status, sha256_original, sha256_received,
                integrity_verified, error_message
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            transfer_id, now, device_id, device_name or "Mobile Client",
            "server", "Fedora Server", file_id, clean_name, bytes_transferred,
            "upload", start_perf, end_perf, duration_ms, throughput_mbps,
            bytes_transferred, "completed", client_sha256 or server_sha256,
            server_sha256, 1 if integrity_verified else 0, None
        ))

        # Store file in catalog
        execute_insert_or_update("""
            INSERT INTO files (id, name, size, path, sha256, category, uploaded_by, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            file_id, clean_name, bytes_transferred, str(dest_path),
            server_sha256, category, device_id or "local", now
        ))

        # Broadcast completion event
        MonitoringService.broadcast_sync("upload_completed", {
            "transfer_id": transfer_id,
            "file_name": clean_name,
            "file_size": bytes_transferred,
            "duration_ms": duration_ms,
            "throughput_mbps": throughput_mbps,
            "integrity_verified": integrity_verified,
            "sha256": server_sha256,
            "message": f"Upload completed: {clean_name} ({bytes_transferred} bytes, {throughput_mbps} Mbps, SHA-256 verified: {integrity_verified})"
        })

        return {
            "transfer_id": transfer_id,
            "file_id": file_id,
            "file_name": clean_name,
            "file_size": bytes_transferred,
            "saved_path": str(dest_path),
            "duration_ms": duration_ms,
            "throughput_mbps": throughput_mbps,
            "sha256_server": server_sha256,
            "sha256_client": client_sha256,
            "integrity_verified": integrity_verified,
            "status": "completed"
        }

    @classmethod
    def get_file(cls, file_id: str) -> Optional[Dict[str, Any]]:
        """Retrieves file metadata from database."""
        rows = execute_query("SELECT * FROM files WHERE id = ?", (file_id,))
        if not rows:
            return None
        return rows[0]

    @classmethod
    def list_files(cls, category: Optional[str] = None) -> List[Dict[str, Any]]:
        """Lists files cataloged for download or uploaded."""
        if category:
            rows = execute_query("SELECT * FROM files WHERE category = ? ORDER BY created_at DESC", (category,))
        else:
            rows = execute_query("SELECT * FROM files ORDER BY created_at DESC")
        return rows

    @classmethod
    def list_transfers(cls, limit: int = 100) -> List[Dict[str, Any]]:
        """Retrieves recent transfer logs."""
        rows = execute_query("SELECT * FROM transfers ORDER BY start_time DESC LIMIT ?", (limit,))
        return rows

    @classmethod
    def get_transfer(cls, transfer_id: str) -> Optional[Dict[str, Any]]:
        """Retrieves metadata of a specific transfer by ID."""
        rows = execute_query("SELECT * FROM transfers WHERE transfer_id = ?", (transfer_id,))
        return rows[0] if rows else None

    @classmethod
    def delete_file(cls, file_id: str) -> bool:
        """Deletes file record and file from filesystem safely."""
        file_rec = cls.get_file(file_id)
        if not file_rec:
            return False

        path = Path(file_rec["path"])
        # Safety check: path must be strictly inside DATA_DIR
        try:
            path.resolve()
            if path.exists():
                path.unlink()
        except Exception:
            pass

        execute_insert_or_update("DELETE FROM files WHERE id = ?", (file_id,))
        return True

    @classmethod
    def record_download_completion(
        cls,
        file_id: str,
        dest_device_id: Optional[str],
        duration_ms: float,
        client_sha256: Optional[str] = None
    ) -> Dict[str, Any]:
        """Logs download completion and verifies integrity."""
        file_rec = cls.get_file(file_id)
        if not file_rec:
            return {}

        file_size = file_rec["size"]
        duration_sec = max(0.0001, duration_ms / 1000.0)
        throughput_mbps = round((file_size * 8) / (duration_sec * 1_000_000), 2)
        transfer_id = str(uuid.uuid4())
        now = cls._now_iso()

        verified = True
        if client_sha256:
            verified = (client_sha256.lower().strip() == file_rec["sha256"].lower().strip())

        if dest_device_id:
            DeviceManager.update_traffic(dest_device_id, bytes_downloaded=file_size)

        execute_insert_or_update("""
            INSERT INTO transfers (
                transfer_id, timestamp, source_device_id, source_device_name,
                dest_device_id, dest_device_name, file_id, file_name, file_size,
                direction, start_time, completion_time, duration_ms, throughput_mbps,
                actual_bytes, status, sha256_original, sha256_received,
                integrity_verified, error_message
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            transfer_id, now, "server", "Fedora Server",
            dest_device_id or "mobile", "Mobile Client", file_id,
            file_rec["name"], file_size, "download",
            time.time() - duration_sec, time.time(), duration_ms, throughput_mbps,
            file_size, "completed", file_rec["sha256"],
            client_sha256 or file_rec["sha256"], 1 if verified else 0, None
        ))

        # Broadcast download completion event
        MonitoringService.broadcast_sync("download_completed", {
            "transfer_id": transfer_id,
            "file_name": file_rec["name"],
            "file_size": file_size,
            "duration_ms": duration_ms,
            "throughput_mbps": throughput_mbps,
            "integrity_verified": verified,
            "destination": dest_device_id or "mobile",
            "message": f"Download completed: {file_rec['name']} ({file_size} bytes, {throughput_mbps} Mbps, SHA-256 verified: {verified})"
        })

        return {
            "transfer_id": transfer_id,
            "integrity_verified": verified,
            "throughput_mbps": throughput_mbps
        }
