import os
import sys
import time
import hashlib
import io
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from fastapi.testclient import TestClient
from app.main import app
from app.database.database import init_db
from app.config import UPLOADS_DIR, SHARED_DIR

def sha256_of_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def test_stage2():
    print("=== STARTING STAGE 2 ACCEPTANCE TESTS (BIDIRECTIONAL FILE TRANSFER) ===")
    init_db()
    client = TestClient(app)

    # 1. TEST: Mobile to PC Upload of 1 MB file
    print("\n--- Test 1: Mobile to PC Upload (1 MB) ---")
    size_1mb = 1024 * 1024  # 1 MB
    data_1mb = os.urandom(size_1mb)
    hash_1mb = sha256_of_bytes(data_1mb)

    upload_file_obj = ("test_1mb_mobile.bin", io.BytesIO(data_1mb), "application/octet-stream")
    upload_res = client.post(
        "/api/upload",
        files={"file": upload_file_obj},
        data={
            "device_id": "test-phone-s23",
            "device_name": "Galaxy S23",
            "client_sha256": hash_1mb
        }
    )
    assert upload_res.status_code == 200, f"Upload failed: {upload_res.text}"
    up_data = upload_res.json()
    print(f"  [OK] Uploaded: {up_data['file_name']}, Size: {up_data['file_size']} bytes")
    print(f"  [OK] Server SHA-256: {up_data['sha256_server']}")
    print(f"  [OK] Client SHA-256: {up_data['sha256_client']}")
    print(f"  [OK] Throughput: {up_data['throughput_mbps']} Mbps in {up_data['duration_ms']} ms")
    print(f"  [OK] Integrity Verified: {up_data['integrity_verified']}")

    assert up_data["integrity_verified"] is True
    assert up_data["sha256_server"] == hash_1mb
    saved_path = Path(up_data["saved_path"])
    assert saved_path.exists(), f"File does not exist on disk at {saved_path}"
    assert saved_path.stat().st_size == size_1mb

    # 2. TEST: Verify Received File on Fedora in Uploads Directory
    print("\n--- Test 2: Verify File Exists in ~/CloudArena/data/uploads/ ---")
    uploads_list = client.get("/api/uploads").json()
    assert any(f["name"] == up_data["file_name"] for f in uploads_list), "Uploaded file missing from uploads catalog"
    print(f"  [OK] Verified file in uploads catalog. Total uploads cataloged: {len(uploads_list)}")

    # 3. TEST: Publish File from PC and Download to Mobile
    print("\n--- Test 3: Publish PC File to Shared Directory & Download to Mobile ---")
    shared_size = 512 * 1024  # 512 KB
    shared_data = os.urandom(shared_size)
    shared_hash = sha256_of_bytes(shared_data)

    publish_res = client.post(
        "/api/upload?category=shared",
        files={"file": ("shared_pc_file.dat", io.BytesIO(shared_data), "application/octet-stream")},
        data={"device_id": "fedora-pc", "device_name": "Fedora Server"}
    )
    assert publish_res.status_code == 200
    pub_data = publish_res.json()
    file_id = pub_data["file_id"]
    print(f"  [OK] Published file ID: {file_id} to shared repository")

    # Mobile requests download
    down_start = time.perf_counter()
    download_res = client.get(f"/api/files/{file_id}/download")
    down_duration_ms = (time.perf_counter() - down_start) * 1000.0

    assert download_res.status_code == 200
    downloaded_bytes = download_res.content
    assert len(downloaded_bytes) == shared_size, "Downloaded byte size does not match published size"
    
    # 4. TEST: Compare SHA-256 Hashes of Downloaded File
    downloaded_hash = sha256_of_bytes(downloaded_bytes)
    print(f"  [OK] Published SHA-256  : {shared_hash}")
    print(f"  [OK] Downloaded SHA-256 : {downloaded_hash}")
    assert downloaded_hash == shared_hash, "Downloaded file SHA-256 mismatch!"
    print("  [OK] Hashes match exactly! Integrity verified.")

    # Report download completion
    report_res = client.post(
        "/api/transfers/complete-download",
        json={
            "file_id": file_id,
            "duration_ms": down_duration_ms,
            "device_id": "test-phone-s23",
            "client_sha256": downloaded_hash
        }
    )
    assert report_res.status_code == 200
    rep_data = report_res.json()
    assert rep_data["integrity_verified"] is True
    print(f"  [OK] Download completion logged: {rep_data['throughput_mbps']} Mbps")

    # 5. TEST: Multi-Size Transfers (1 KB, 100 KB, 10 MB)
    print("\n--- Test 5: Multi-Size Uploads (1 KB, 100 KB, 10 MB) ---")
    sizes = [
        ("1 KB", 1024),
        ("100 KB", 100 * 1024),
        ("10 MB", 10 * 1024 * 1024)
    ]
    for label, sz in sizes:
        test_bytes = os.urandom(sz)
        test_h = sha256_of_bytes(test_bytes)
        res = client.post(
            "/api/upload",
            files={"file": (f"test_{label.replace(' ', '_')}.bin", io.BytesIO(test_bytes), "application/octet-stream")},
            data={"client_sha256": test_h}
        )
        assert res.status_code == 200
        d = res.json()
        assert d["integrity_verified"] is True
        print(f"  [OK] {label} upload: {d['throughput_mbps']} Mbps, duration: {d['duration_ms']} ms, verified: True")

    # 6. TEST: Security & Path Traversal Prevention
    print("\n--- Test 6: Path Traversal Prevention ---")
    unsafe_name = "../../../../evil_file.txt"
    evil_bytes = b"malicious content"
    res_evil = client.post(
        "/api/upload",
        files={"file": (unsafe_name, io.BytesIO(evil_bytes), "text/plain")}
    )
    assert res_evil.status_code == 200
    evil_d = res_evil.json()
    # Ensure sanitized filename contains no directory navigation
    assert ".." not in evil_d["file_name"]
    evil_path = Path(evil_d["saved_path"])
    assert UPLOADS_DIR in evil_path.parents or evil_path.parent == UPLOADS_DIR
    print(f"  [OK] Sanitized '{unsafe_name}' -> '{evil_d['file_name']}' safely inside uploads directory.")

    # 7. TEST: Transfer History Persistence
    print("\n--- Test 7: Verify Transfer History Persistence in SQLite ---")
    transfers = client.get("/api/transfers").json()
    assert len(transfers) >= 5, "Transfer history should contain all performed transfers"
    for t in transfers[:5]:
        assert "throughput_mbps" in t
        assert "integrity_verified" in t
        assert t["integrity_verified"] == 1
    print(f"  [OK] All {len(transfers)} transfers recorded with SHA-256 integrity and throughput.")

    print("\n=== ALL STAGE 2 ACCEPTANCE TESTS PASSED SUCCESSFULLY! ===")

if __name__ == "__main__":
    test_stage2()
