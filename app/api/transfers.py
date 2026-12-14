import os
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, Form, Query, HTTPException, Response
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional, List, Dict, Any

from app.services.transfer_manager import TransferManager

router = APIRouter(prefix="/api", tags=["File Transfers"])

class DownloadCompletionReport(BaseModel):
    file_id: str
    duration_ms: float
    device_id: Optional[str] = None
    client_sha256: Optional[str] = None

@router.post("/upload")
@router.post("/files/upload")
async def upload_file(
    file: UploadFile = File(...),
    device_id: Optional[str] = Form(None),
    device_name: Optional[str] = Form(None),
    client_sha256: Optional[str] = Form(None),
    category: str = Query("uploads", description="Target storage bucket: uploads or shared")
):
    """
    Receives file from mobile or PC, saves to disk, calculates SHA-256,
    measures throughput, and verifies integrity.
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file selected")

    try:
        result = TransferManager.save_uploaded_stream(
            file_obj=file.file,
            filename=file.filename,
            category=category,
            device_id=device_id,
            device_name=device_name,
            client_sha256=client_sha256
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=413, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@router.get("/uploads")
@router.get("/files/uploads")
def list_uploads():
    """Lists files received from mobile devices stored in uploads repository."""
    return TransferManager.list_files(category="uploads")

@router.get("/files")
def list_available_files(category: Optional[str] = None):
    """Lists files available for download."""
    return TransferManager.list_files(category=category)

@router.get("/files/{file_id}")
def get_file_metadata(file_id: str):
    """Retrieves metadata of a specific file."""
    f = TransferManager.get_file(file_id)
    if not f:
        raise HTTPException(status_code=404, detail="File not found")
    return f

@router.get("/files/{file_id}/download")
def download_file(file_id: str):
    """Downloads the selected file with proper Content-Disposition header."""
    file_rec = TransferManager.get_file(file_id)
    if not file_rec:
        raise HTTPException(status_code=404, detail="File not found")

    file_path = Path(file_rec["path"])
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File missing from storage disk")

    return FileResponse(
        path=str(file_path),
        filename=file_rec["name"],
        media_type="application/octet-stream",
        headers={
            "X-SHA256-Checksum": file_rec["sha256"],
            "Access-Control-Expose-Headers": "X-SHA256-Checksum"
        }
    )

@router.delete("/files/{file_id}")
def delete_file(file_id: str):
    """Deletes a file safely after user confirmation."""
    deleted = TransferManager.delete_file(file_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="File not found or could not be deleted")
    return {"status": "success", "message": "File deleted successfully"}

@router.get("/transfers")
def list_transfers(limit: int = 100):
    """Retrieves all historical file transfer records."""
    return TransferManager.list_transfers(limit=limit)

@router.get("/transfers/{transfer_id}")
def get_transfer_by_id(transfer_id: str):
    """Retrieves details of a specific transfer by ID."""
    t = TransferManager.get_transfer(transfer_id)
    if not t:
        raise HTTPException(status_code=404, detail="Transfer record not found")
    return t

@router.post("/transfers/complete-download")
def report_download_complete(payload: DownloadCompletionReport):
    """Logs download completion from client side, computing throughput and integrity."""
    result = TransferManager.record_download_completion(
        file_id=payload.file_id,
        dest_device_id=payload.device_id,
        duration_ms=payload.duration_ms,
        client_sha256=payload.client_sha256
    )
    if not result:
        raise HTTPException(status_code=404, detail="File record not found")
    return result
