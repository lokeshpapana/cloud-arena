import os
import sys
import json
import time
import io
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from fastapi.testclient import TestClient
from app.main import app
from app.database.database import init_db
from app.services.monitoring_service import MonitoringService

def test_stage3():
    print("=== STARTING STAGE 3 ACCEPTANCE TESTS (COMMUNICATION MONITORING & WEBSOCKETS) ===")
    init_db()
    with TestClient(app) as client:
        # 1. TEST: Connect to Live WebSocket at /ws/monitor
        print("\n--- Test 1: WebSocket Connection & Handshake ---")
        with client.websocket_connect("/ws/monitor?client_id=tester-1") as ws:
            print("  [OK] Successfully connected to /ws/monitor WebSocket")

            # Send a ping and receive pong
            ws.send_text("ping")
            pong_res = ws.receive_text()
            pong_data = json.loads(pong_res)
            assert pong_data["type"] == "pong", f"Expected pong, got {pong_res}"
            print("  [OK] Ping/Pong handshake confirmed")

            # 2. TEST: Device Registration Broadcast Event
            print("\n--- Test 2: Device Event Real-time Observation ---")
            device_payload = {
                "device_id": "monitored-device-99",
                "name": "OnePlus 11 (Monitored)",
                "device_type": "mobile",
                "user_agent": "Mozilla/5.0 Android"
            }
            res_reg = client.post("/api/devices/register", json=device_payload)
            assert res_reg.status_code == 200

            # Receive broadcast on WebSocket
            event_raw = ws.receive_text()
            event_data = json.loads(event_raw)
            print(f"  [OK] Received live event over WebSocket: type='{event_data['type']}', message='{event_data['message']}'")
            assert event_data["type"] == "device_connected"
            assert event_data["device_id"] == "monitored-device-99"

            # 3. TEST: File Upload Broadcast Events (Started & Completed)
            print("\n--- Test 3: Upload Transfer Real-time Observation ---")
            test_payload = b"Live WebSocket transfer monitoring payload " * 1000  # ~43 KB
            res_upload = client.post(
                "/api/upload",
                files={"file": ("live_stream_test.txt", io.BytesIO(test_payload), "text/plain")},
                data={"device_id": "monitored-device-99", "device_name": "OnePlus 11 (Monitored)"}
            )
            assert res_upload.status_code == 200

            # Verify upload_started event received
            msg1 = json.loads(ws.receive_text())
            print(f"  [OK] Received live event: type='{msg1['type']}', file='{msg1.get('file_name')}'")
            assert msg1["type"] == "upload_started"
            assert msg1["file_name"] == "live_stream_test.txt"

            # Verify upload_completed event received
            msg2 = json.loads(ws.receive_text())
            print(f"  [OK] Received live event: type='{msg2['type']}', throughput='{msg2.get('throughput_mbps')} Mbps', verified={msg2.get('integrity_verified')}")
            assert msg2["type"] == "upload_completed"
            assert msg2["integrity_verified"] is True
            assert msg2["throughput_mbps"] > 0

        # 4. TEST: REST Events Buffer Verification
        print("\n--- Test 4: REST Events Buffer /api/monitor/events ---")
        res_events = client.get("/api/monitor/events?limit=20")
        assert res_events.status_code == 200
        events_list = res_events.json()
        assert len(events_list) >= 3, "Events buffer should contain recent events"
        event_types = [e["type"] for e in events_list]
        print(f"  [OK] Verified persistent event types in buffer: {set(event_types)}")
        assert "device_connected" in event_types
        assert "upload_started" in event_types
        assert "upload_completed" in event_types

    print("\n=== ALL STAGE 3 ACCEPTANCE TESTS PASSED SUCCESSFULLY! ===")

if __name__ == "__main__":
    test_stage3()
