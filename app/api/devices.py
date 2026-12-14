from fastapi import APIRouter, Request, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from app.services.device_manager import DeviceManager

router = APIRouter(prefix="/api/devices", tags=["Devices"])

class DeviceRegisterRequest(BaseModel):
    device_id: str = Field(..., description="Unique client identifier (UUID)")
    name: str = Field(..., description="Device name e.g. Pixel 7 or Lokesh PC")
    device_type: str = Field("mobile", description="mobile, desktop, tablet, or server")
    user_agent: Optional[str] = Field(None, description="Browser User-Agent")

class HeartbeatRequest(BaseModel):
    device_id: str

class DisconnectRequest(BaseModel):
    device_id: str
    reason: Optional[str] = "User disconnected"

@router.get("")
def list_devices(include_history: bool = True):
    """Lists currently connected CloudArena application devices."""
    active = DeviceManager.list_active_devices()
    all_devs = DeviceManager.list_all_devices()
    history = DeviceManager.get_connection_history(limit=30) if include_history else []
    return {
        "active_devices": active,
        "active_count": len(active),
        "total_known_devices": len(all_devs),
        "all_devices": all_devs,
        "history": history
    }

@router.get("/{device_id}")
def get_device_details(device_id: str):
    """Retrieves metadata and status for a specific device."""
    device = DeviceManager.get_device(device_id)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    return device

@router.post("/register")
def register_device(payload: DeviceRegisterRequest, request: Request):
    """Registers an active client device."""
    client_ip = request.client.host if request.client else "127.0.0.1"
    ua = payload.user_agent or request.headers.get("user-agent", "")
    
    device = DeviceManager.register_device(
        device_id=payload.device_id,
        name=payload.name,
        ip_address=client_ip,
        device_type=payload.device_type,
        user_agent=ua
    )
    return {
        "status": "success",
        "message": f"Device '{payload.name}' registered successfully",
        "device": device
    }

@router.post("/heartbeat")
def record_heartbeat(payload: HeartbeatRequest):
    """Updates device heartbeat to maintain connected status."""
    updated = DeviceManager.update_heartbeat(payload.device_id)
    if not updated:
        raise HTTPException(status_code=404, detail="Device not found or not registered")
    return {"status": "success", "device_id": payload.device_id}

@router.post("/disconnect")
def disconnect_device(payload: DisconnectRequest):
    """Marks a device as disconnected."""
    disconnected = DeviceManager.disconnect_device(payload.device_id, reason=payload.reason or "Explicit disconnect")
    return {"status": "success", "disconnected": disconnected}
