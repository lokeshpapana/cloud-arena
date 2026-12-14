import os
import platform
import time
from fastapi import APIRouter, Request
from app.services.network_monitor import (
    get_local_ip,
    get_network_interfaces,
    get_active_interface,
    scan_network_devices,
    get_system_resources
)
from app.services.device_manager import DeviceManager
from app.config import DEFAULT_PORT

router = APIRouter(prefix="/api/system", tags=["System"])
health_router = APIRouter(prefix="/api", tags=["Health"])

SERVER_START_TIME = time.time()

@health_router.get("/health")
def api_health(request: Request):
    """Health check endpoint for connectivity tests."""
    local_ip = get_local_ip()
    port = request.url.port or DEFAULT_PORT
    return {
        "status": "ok",
        "app_name": "CloudArena",
        "version": "1.0.0",
        "local_ip": local_ip,
        "port": port,
        "access_url": f"http://{local_ip}:{port}",
        "uptime_seconds": int(time.time() - SERVER_START_TIME)
    }

@router.get("/status")
def get_system_status(request: Request):
    """Returns server status, uptime, host details, and access URL."""
    local_ip = get_local_ip()
    port = request.url.port or DEFAULT_PORT
    uptime_seconds = int(time.time() - SERVER_START_TIME)

    active_devices = DeviceManager.list_active_devices()

    return {
        "status": "online",
        "app_name": "CloudArena",
        "version": "1.0.0",
        "os": f"{platform.system()} {platform.release()}",
        "node": platform.node(),
        "python_version": platform.python_version(),
        "uptime_seconds": uptime_seconds,
        "uptime_formatted": f"{uptime_seconds // 3600}h {(uptime_seconds % 3600) // 60}m {uptime_seconds % 60}s",
        "local_ip": local_ip,
        "port": port,
        "access_url": f"http://{local_ip}:{port}",
        "active_devices_count": len(active_devices),
        "instructions": {
            "step_1": "Connect your Android phone to the PC's Wi-Fi Hotspot or the same Wi-Fi network.",
            "step_2": f"Open Chrome/Firefox on Android and navigate to: http://{local_ip}:{port}",
            "step_3": "Your phone will automatically register and appear in the Connected Devices dashboard."
        }
    }

@router.get("/network")
def get_network_info(request: Request):
    """
    Returns active network interface, all interfaces, and network ARP/neighbor scan.
    Clearly distinguishes network neighbor devices from active CloudArena application clients.
    """
    local_ip = get_local_ip()
    port = request.url.port or DEFAULT_PORT
    active_iface = get_active_interface(local_ip)
    interfaces = get_network_interfaces()
    network_neighbors = scan_network_devices()

    return {
        "local_ip": local_ip,
        "port": port,
        "access_url": f"http://{local_ip}:{port}",
        "active_interface": active_iface,
        "all_interfaces": interfaces,
        "network_neighbors": network_neighbors,
        "note": "Network neighbors are detected via OS ARP/neighbor cache. Active application devices are listed under /api/devices."
    }

@router.get("/resources")
def get_resource_metrics():
    """Returns real-time CPU, RAM and disk usage metrics."""
    return get_system_resources()
