import os
import sys
import time
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from fastapi.testclient import TestClient
from app.main import app
from app.database.database import init_db
from app.services.network_monitor import get_local_ip, get_network_interfaces, scan_network_devices, get_system_resources
from app.services.device_manager import DeviceManager

def test_stage1():
    print("=== STARTING STAGE 1 ACCEPTANCE TESTS ===")
    init_db()
    client = TestClient(app)

    # 1. Local IP auto-detection test
    local_ip = get_local_ip()
    print(f"[TEST 1] Auto-detected Local IP: {local_ip}")
    assert local_ip is not None and len(local_ip) > 0, "Failed to detect local IP"

    # 2. Network interfaces detection
    ifaces = get_network_interfaces()
    print(f"[TEST 2] Network Interfaces count: {len(ifaces)}")
    assert len(ifaces) > 0, "No network interfaces detected"

    # 3. Supplementary ARP / Neighbor scan test
    neighbors = scan_network_devices()
    print(f"[TEST 3] Network ARP/Neighbor entries found: {len(neighbors)}")
    assert isinstance(neighbors, list), "Network scan should return a list"

    # 4. System Status API Test
    res = client.get("/api/system/status")
    assert res.status_code == 200, f"Status API failed: {res.text}"
    status_data = res.json()
    print(f"[TEST 4] Status API response: {status_data['status']}, URL: {status_data['access_url']}")
    assert status_data["status"] == "online"
    assert "access_url" in status_data

    # 5. System Resources API Test
    res_resources = client.get("/api/system/resources")
    assert res_resources.status_code == 200, f"Resources API failed: {res_resources.text}"
    res_data = res_resources.json()
    print(f"[TEST 5] System CPU: {res_data['cpu_percent']}%, RAM: {res_data['ram']['percent']}%")
    assert "cpu_percent" in res_data
    assert "ram" in res_data

    # 6. Device Registration Test
    test_device_id = "test-android-device-01"
    reg_payload = {
        "device_id": test_device_id,
        "name": "Samsung Galaxy S23 (Test)",
        "device_type": "mobile",
        "user_agent": "Mozilla/5.0 (Linux; Android 14; Mobile)"
    }
    res_reg = client.post("/api/devices/register", json=reg_payload)
    assert res_reg.status_code == 200, f"Registration failed: {res_reg.text}"
    reg_data = res_reg.json()
    print(f"[TEST 6] Registered device: {reg_data['device']['name']}")
    assert reg_data["device"]["status"] == "connected"

    # 7. Device Heartbeat Test
    res_hb = client.post("/api/devices/heartbeat", json={"device_id": test_device_id})
    assert res_hb.status_code == 200, f"Heartbeat failed: {res_hb.text}"
    print(f"[TEST 7] Heartbeat updated successfully for {test_device_id}")

    # 8. Device Listing Test
    res_list = client.get("/api/devices")
    assert res_list.status_code == 200
    list_data = res_list.json()
    print(f"[TEST 8] Active devices count: {list_data['active_count']}")
    active_ids = [d["id"] for d in list_data["active_devices"]]
    assert test_device_id in active_ids, "Registered device not found in active devices list"

    # 9. Disconnect Test
    res_dc = client.post("/api/devices/disconnect", json={"device_id": test_device_id, "reason": "Test disconnect"})
    assert res_dc.status_code == 200
    dev_after = DeviceManager.get_device(test_device_id)
    print(f"[TEST 9] Disconnect status: {dev_after['status']}")
    assert dev_after["status"] == "disconnected"

    # 10. Re-register and test timeout logic
    DeviceManager.register_device(test_device_id, "AutoTimeout Device", "192.168.1.55", "mobile")
    # Manually backdate heartbeat
    from app.database.database import execute_insert_or_update
    from datetime import datetime, timezone, timedelta
    old_time = (datetime.now(timezone.utc) - timedelta(seconds=20)).isoformat()
    execute_insert_or_update("UPDATE devices SET last_heartbeat = ? WHERE id = ?", (old_time, test_device_id))
    
    timed_out_ids = DeviceManager.check_timeouts()
    print(f"[TEST 10] Timed out devices swept: {timed_out_ids}")
    assert test_device_id in timed_out_ids, "Timed out device was not swept"
    assert DeviceManager.get_device(test_device_id)["status"] == "disconnected"

    print("=== ALL STAGE 1 ACCEPTANCE TESTS PASSED SUCCESSFULLY! ===")

if __name__ == "__main__":
    test_stage1()
