import time
import json
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
from app.config import HEARTBEAT_TIMEOUT
from app.database.database import execute_query, execute_insert_or_update
from app.services.monitoring_service import MonitoringService

class DeviceManager:
    """
    Manages active CloudArena application devices, their sessions,
    heartbeats, and connection histories.
    """

    @staticmethod
    def _now_iso() -> str:
        return datetime.now(timezone.utc).isoformat()

    @classmethod
    def register_device(cls, device_id: str, name: str, ip_address: str, 
                        device_type: str = "mobile", user_agent: str = "") -> Dict[str, Any]:
        """Registers a device or reactivates an existing device session."""
        now = cls._now_iso()
        existing = execute_query("SELECT * FROM devices WHERE id = ?", (device_id,))
        
        if existing:
            execute_insert_or_update("""
                UPDATE devices 
                SET name = ?, ip_address = ?, device_type = ?, status = 'connected',
                    last_heartbeat = ?, last_activity = ?, user_agent = ?, disconnected_at = NULL
                WHERE id = ?
            """, (name, ip_address, device_type, now, now, user_agent, device_id))
        else:
            execute_insert_or_update("""
                INSERT INTO devices (id, name, ip_address, device_type, status,
                                     connected_at, last_heartbeat, last_activity, user_agent,
                                     bytes_uploaded, bytes_downloaded)
                VALUES (?, ?, ?, ?, 'connected', ?, ?, ?, ?, 0, 0)
            """, (device_id, name, ip_address, device_type, now, now, now, user_agent))

        # Log connection history event
        execute_insert_or_update("""
            INSERT INTO connection_history (device_id, ip_address, event, timestamp, details)
            VALUES (?, ?, 'connect', ?, ?)
        """, (device_id, ip_address, now, f"Device '{name}' ({device_type}) connected"))

        # Broadcast real-time event to WebSockets
        MonitoringService.broadcast_sync("device_connected", {
            "device_id": device_id,
            "name": name,
            "ip_address": ip_address,
            "device_type": device_type,
            "message": f"Device '{name}' ({ip_address}) connected"
        })

        return cls.get_device(device_id)

    @classmethod
    def update_heartbeat(cls, device_id: str) -> bool:
        """Updates last_heartbeat and last_activity timestamps."""
        now = cls._now_iso()
        rows = execute_insert_or_update("""
            UPDATE devices 
            SET last_heartbeat = ?, last_activity = ?, status = 'connected', disconnected_at = NULL
            WHERE id = ?
        """, (now, now, device_id))
        return bool(rows)

    @classmethod
    def disconnect_device(cls, device_id: str, reason: str = "Client requested disconnect") -> bool:
        """Marks a device as disconnected and records in history."""
        device = cls.get_device(device_id)
        if not device or device["status"] == "disconnected":
            return False

        now = cls._now_iso()
        execute_insert_or_update("""
            UPDATE devices 
            SET status = 'disconnected', disconnected_at = ?
            WHERE id = ?
        """, (now, device_id))

        execute_insert_or_update("""
            INSERT INTO connection_history (device_id, ip_address, event, timestamp, details)
            VALUES (?, ?, 'disconnect', ?, ?)
        """, (device_id, device["ip_address"], now, reason))

        # Broadcast real-time event to WebSockets
        MonitoringService.broadcast_sync("device_disconnected", {
            "device_id": device_id,
            "name": device["name"],
            "ip_address": device["ip_address"],
            "reason": reason,
            "message": f"Device '{device['name']}' disconnected ({reason})"
        })
        return True

    @classmethod
    def get_device(cls, device_id: str) -> Optional[Dict[str, Any]]:
        """Retrieves details of a specific device."""
        rows = execute_query("SELECT * FROM devices WHERE id = ?", (device_id,))
        if not rows:
            return None
        return cls._enrich_device(rows[0])

    @classmethod
    def list_active_devices(cls) -> List[Dict[str, Any]]:
        """Returns all currently connected devices."""
        rows = execute_query("SELECT * FROM devices WHERE status = 'connected' ORDER BY last_activity DESC")
        return [cls._enrich_device(r) for r in rows]

    @classmethod
    def list_all_devices(cls) -> List[Dict[str, Any]]:
        """Returns all devices (connected and disconnected)."""
        rows = execute_query("SELECT * FROM devices ORDER BY status ASC, last_activity DESC")
        return [cls._enrich_device(r) for r in rows]

    @classmethod
    def get_connection_history(cls, limit: int = 50) -> List[Dict[str, Any]]:
        """Returns recent connection history events."""
        return execute_query("SELECT * FROM connection_history ORDER BY id DESC LIMIT ?", (limit,))

    @classmethod
    def update_traffic(cls, device_id: str, bytes_uploaded: int = 0, bytes_downloaded: int = 0):
        """Increments upload/download byte counters for a device."""
        now = cls._now_iso()
        execute_insert_or_update("""
            UPDATE devices 
            SET bytes_uploaded = bytes_uploaded + ?,
                bytes_downloaded = bytes_downloaded + ?,
                last_activity = ?
            WHERE id = ?
        """, (bytes_uploaded, bytes_downloaded, now, device_id))

    @classmethod
    def check_timeouts(cls) -> List[str]:
        """
        Sweeps connected devices and marks those without recent heartbeats as disconnected.
        Returns list of timed-out device IDs.
        """
        now_dt = datetime.now(timezone.utc)
        active = cls.list_active_devices()
        timed_out = []

        for d in active:
            try:
                hb_dt = datetime.fromisoformat(d["last_heartbeat"])
                elapsed = (now_dt - hb_dt).total_seconds()
                if elapsed > HEARTBEAT_TIMEOUT:
                    cls.disconnect_device(d["id"], reason=f"Heartbeat timeout ({elapsed:.1f}s > {HEARTBEAT_TIMEOUT}s)")
                    timed_out.append(d["id"])
            except Exception:
                continue

        return timed_out

    @classmethod
    def _enrich_device(cls, dev: Dict[str, Any]) -> Dict[str, Any]:
        """Calculates connection duration and human-readable stats."""
        d = dict(dev)
        try:
            now_dt = datetime.now(timezone.utc)
            conn_dt = datetime.fromisoformat(d["connected_at"])
            end_dt = datetime.fromisoformat(d["disconnected_at"]) if d.get("disconnected_at") else now_dt
            duration_sec = max(0, int((end_dt - conn_dt).total_seconds()))
            d["duration_seconds"] = duration_sec
            d["duration_formatted"] = f"{duration_sec // 60}m {duration_sec % 60}s"
            
            # Last seen delta
            hb_dt = datetime.fromisoformat(d["last_heartbeat"])
            d["seconds_since_heartbeat"] = max(0, round((now_dt - hb_dt).total_seconds(), 1))
        except Exception:
            d["duration_seconds"] = 0
            d["duration_formatted"] = "0m 0s"
            d["seconds_since_heartbeat"] = 0

        return d
