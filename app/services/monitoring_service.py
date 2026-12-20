import asyncio
import json
import time
from datetime import datetime, timezone
from typing import Dict, Any, List, Set, Optional
from fastapi import WebSocket

class MonitoringService:
    """
    Central event broker for real-time WebSocket communication monitoring.
    Maintains subscriber connections and broadcasts transfer and device events
    without blocking disk or network I/O.
    """

    _subscribers: Set[WebSocket] = set()
    _recent_events: List[Dict[str, Any]] = []
    _active_transfers: Dict[str, Dict[str, Any]] = {}
    _max_recent: int = 150
    _event_loop: Optional[asyncio.AbstractEventLoop] = None

    @classmethod
    def set_event_loop(cls, loop: asyncio.AbstractEventLoop):
        """Stores the primary server event loop for threadsafe coroutine dispatch."""
        cls._event_loop = loop

    @classmethod
    def _now_iso(cls) -> str:
        return datetime.now(timezone.utc).isoformat()

    @classmethod
    async def register_subscriber(cls, websocket: WebSocket):
        """Registers a subscriber without racing the client's first command.

        The previous implementation pushed the event backlog immediately,
        which made a client's first ping receive an unrelated event. Clients
        can obtain the backlog through ``/api/monitor/events`` and live events
        continue to stream through this socket.
        """
        cls._subscribers.add(websocket)

    @classmethod
    def remove_subscriber(cls, websocket: WebSocket):
        """Removes a disconnected WebSocket."""
        cls._subscribers.discard(websocket)

    @classmethod
    def broadcast_sync(cls, event_type: str, data: Dict[str, Any]):
        """
        Thread-safe and synchronous entry point to broadcast an event.
        Dispatches to the running asyncio event loop if available.
        """
        payload = {
            "type": event_type,
            "timestamp": cls._now_iso(),
            "epoch_ms": round(time.time() * 1000, 2),
            **data
        }

        # Store in recent events ring buffer
        cls._recent_events.append(payload)
        if len(cls._recent_events) > cls._max_recent:
            cls._recent_events.pop(0)

        # Update active transfers tracker if applicable
        if "transfer_id" in data:
            tid = data["transfer_id"]
            if event_type.endswith("_started"):
                cls._active_transfers[tid] = payload
            elif event_type.endswith("_progress"):
                if tid in cls._active_transfers:
                    cls._active_transfers[tid].update(payload)
            elif event_type.endswith("_completed") or event_type.endswith("_failed"):
                cls._active_transfers.pop(tid, None)

        # Send asynchronously to all active subscribers via threadsafe event loop dispatch
        if cls._event_loop and cls._event_loop.is_running():
            asyncio.run_coroutine_threadsafe(cls._broadcast_async(payload), cls._event_loop)
        else:
            try:
                loop = asyncio.get_running_loop()
                loop.create_task(cls._broadcast_async(payload))
            except RuntimeError:
                pass

    @classmethod
    async def _broadcast_async(cls, payload: Dict[str, Any]):
        """Async distribution of serialized event to active WebSockets."""
        msg = json.dumps(payload)
        dead = []
        for ws in list(cls._subscribers):
            try:
                await ws.send_text(msg)
            except Exception:
                dead.append(ws)

        for ws in dead:
            cls.remove_subscriber(ws)

    @classmethod
    def get_recent_events(cls, limit: int = 50) -> List[Dict[str, Any]]:
        """Returns the most recent events buffer."""
        return cls._recent_events[-limit:]

    @classmethod
    def get_active_transfers(cls) -> List[Dict[str, Any]]:
        """Returns currently active transfers."""
        return list(cls._active_transfers.values())
