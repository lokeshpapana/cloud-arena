import os
from pathlib import Path
from fastapi import APIRouter, HTTPException, Query, Response, Request
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

from app.services.baseline_engine import BaselineEngine, BASELINE_TARGET_SPECS
from app.config import DEFAULT_PORT

router = APIRouter(prefix="/api/benchmark/baseline", tags=["Baseline Benchmark"])

class BaselineRecordPayload(BaseModel):
    run_id: Optional[str] = None
    direction: str = Field(..., description="'upload' or 'download'")
    filename: str
    target_size_label: str = Field(..., description="e.g. T1, T2, ... T8")
    original_size_bytes: int
    transferred_bytes: int
    transfer_start_iso: Optional[str] = None
    transfer_completion_iso: Optional[str] = None
    transfer_duration_ms: float
    end_to_end_duration_ms: Optional[float] = None
    sha256_source: Optional[str] = ""
    sha256_dest: Optional[str] = ""
    integrity_verified: bool = True
    http_status: int = 200
    error_details: Optional[str] = None
    test_configuration: str = Field("measured_run_1", description="e.g. warmup, measured_run_1..5")

class BaselineStartPayload(BaseModel):
    target_size_label: str = Field("T1", description="Target size label e.g. T1..T8, or 'ALL'")
    direction: str = Field("both", description="'upload', 'download', or 'both'")
    runs_per_size: int = Field(5, description="Number of measured runs to execute (minimum 5)")
    include_warmup: bool = Field(True, description="Whether to execute 1 warm-up run first")

@router.get("")
def get_baseline_results(direction: Optional[str] = Query(None)):
    """Retrieves all raw uncompressed baseline benchmark runs and summary statistics."""
    runs = BaselineEngine.list_runs(direction=direction, limit=500)
    summary = BaselineEngine.compute_summary_statistics()
    return {
        "summary": summary,
        "runs": runs,
        "count": len(runs)
    }

@router.get("/files")
def list_test_files():
    """Lists deterministic test files T1 (100 KB) through T8 (100 MB) with SHA-256 hashes."""
    return BaselineEngine.list_baseline_files()

@router.get("/files/{size_label}/download")
def download_test_file(size_label: str):
    """Downloads the exact deterministic test file for size label (T1..T8)."""
    file_info = BaselineEngine.get_test_file_by_label(size_label)
    if not file_info:
        raise HTTPException(status_code=404, detail=f"Target size '{size_label}' not found. Use T1..T8.")

    file_path = Path(file_info["path"])
    return FileResponse(
        path=str(file_path),
        filename=file_info["name"],
        media_type="application/octet-stream",
        headers={
            "X-SHA256-Checksum": file_info["sha256"],
            "X-Target-Size-Label": file_info["label"],
            "Access-Control-Expose-Headers": "X-SHA256-Checksum, X-Target-Size-Label"
        }
    )

@router.post("/record")
def record_baseline_run(payload: BaselineRecordPayload, request: Request):
    """
    Records an individual uncompressed transfer run from Android or client.
    Captures duration, byte throughput, and SHA-256 verification.
    """
    data = payload.dict()
    data["server_port"] = request.url.port or DEFAULT_PORT
    run_id = BaselineEngine.record_run(data)
    return {
        "status": "success",
        "run_id": run_id,
        "message": f"Baseline {payload.direction} run recorded successfully"
    }

@router.post("/start")
def start_baseline_benchmark(payload: BaselineStartPayload):
    """
    Coordinates or prepares a baseline benchmark session.
    Returns target specifications, required runs, and test file endpoints.
    """
    labels = [spec["label"] for spec in BASELINE_TARGET_SPECS] if payload.target_size_label.upper() == "ALL" else [payload.target_size_label.upper()]
    specs = [s for s in BASELINE_TARGET_SPECS if s["label"] in labels]
    if not specs:
        raise HTTPException(status_code=400, detail=f"Invalid target size: {payload.target_size_label}")

    plan = []
    for s in specs:
        file_info = BaselineEngine.get_test_file_by_label(s["label"])
        plan.append({
            "target_label": s["label"],
            "filename": s["name"],
            "size_bytes": s["size"],
            "sha256": file_info["sha256"],
            "download_url": f"/api/benchmark/baseline/files/{s['label']}/download",
            "upload_url": "/api/files/upload?category=uploads",
            "warmup_runs": 1 if payload.include_warmup else 0,
            "measured_runs": payload.runs_per_size,
            "directions": ["upload", "download"] if payload.direction == "both" else [payload.direction]
        })

    return {
        "status": "ready",
        "test_plan": plan,
        "total_targets": len(plan),
        "notes": "RAW TRANSFER ONLY: No compression, no delta encoding, no quantization. Measure genuine network transfer."
    }

@router.get("/export")
def export_baseline_results(format: str = Query("csv", pattern="^(csv|json)$")):
    """Exports raw baseline benchmark runs and summary statistics as RFC-4180 CSV or JSON."""
    if format == "csv":
        csv_text = BaselineEngine.export_csv()
        return Response(
            content=csv_text,
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=cloudarena_raw_baseline_benchmarks.csv"}
        )
    else:
        json_data = BaselineEngine.export_json()
        return json_data

@router.get("/{run_id}")
def get_baseline_run_details(run_id: str):
    """Retrieves detailed metrics of a specific baseline run."""
    run = BaselineEngine.get_run(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Baseline run not found")
    return run
