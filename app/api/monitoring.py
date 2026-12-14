from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from typing import Optional, List, Dict, Any

from app.services.monitoring_service import MonitoringService

router = APIRouter(tags=["Communication Monitoring"])

@router.websocket("/ws/monitor")
async def websocket_monitor_endpoint(websocket: WebSocket, client_id: Optional[str] = Query(None)):
    """
    Live real-time WebSocket connection for monitoring device connectivity,
    file transfers, throughput, and error events.
    """
    await websocket.accept()
    await MonitoringService.register_subscriber(websocket)
    try:
        while True:
            # Keep socket alive and receive client messages / pings
            data = await websocket.receive_text()
            # If client sends a ping or query, acknowledge
            if data == "ping":
                await websocket.send_text('{"type": "pong"}')
    except WebSocketDisconnect:
        MonitoringService.remove_subscriber(websocket)
    except Exception:
        MonitoringService.remove_subscriber(websocket)

@router.get("/api/monitor/events")
def get_monitor_events(limit: int = 50):
    """Retrieves recent real-time communication events buffer."""
    return MonitoringService.get_recent_events(limit=limit)

@router.get("/api/monitor/active")
def get_active_transfers():
    """Retrieves active file transfers in progress."""
    return MonitoringService.get_active_transfers()
