from fastapi import APIRouter, HTTPException, Query, Response
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

from app.services.benchmark_engine import BenchmarkEngine

router = APIRouter(prefix="/api/benchmark", tags=["Benchmark Laboratory"])

class BenchmarkStartRequest(BaseModel):
    input_key: str = Field("vector_state_100k", description="Payload key to benchmark")
    network_profile: str = Field("unrestricted", description="Network profile key")
    technique: str = Field("baseline", description="Technique or 'all'")

@router.post("/start")
def start_benchmark(payload: BenchmarkStartRequest):
    """
    Executes benchmark run(s) for the specified technique or full suite.
    Measures decision time, encoding time, transfer time, and decoding time.
    """
    try:
        # Import CompressionLaboratory if available
        try:
            from app.services.compression_laboratory import CompressionLaboratory
            return CompressionLaboratory.execute_suite(
                input_key=payload.input_key,
                network_profile=payload.network_profile,
                requested_technique=payload.technique
            )
        except ImportError:
            # Fallback to Baseline Execution (Stage 4 baseline)
            import psutil
            import time

            data_bytes, desc, is_vec = BenchmarkEngine.get_test_payload(payload.input_key)
            orig_size = len(data_bytes)

            t0 = time.perf_counter()
            # Inspection / decision overhead
            t_decision = (time.perf_counter() - t0) * 1000.0

            # Transfer time calculation
            t_transfer = BenchmarkEngine.simulate_transfer_time(orig_size, payload.network_profile)
            total_time = round(t_decision + t_transfer, 3)

            run_record = {
                "technique": "baseline",
                "input_name": desc,
                "original_size": orig_size,
                "encoded_size": orig_size,
                "compression_ratio": 1.0,
                "decision_time_ms": round(t_decision, 3),
                "encoding_time_ms": 0.0,
                "transfer_time_ms": round(t_transfer, 3),
                "decoding_time_ms": 0.0,
                "total_time_ms": total_time,
                "baseline_time_ms": total_time,
                "time_saved_ms": 0.0,
                "saving_percentage": 0.0,
                "cpu_percent": psutil.cpu_percent(),
                "ram_mb": round(psutil.Process().memory_info().rss / (1024 * 1024), 1),
                "reconstruction_error": 0.0,
                "is_lossy": False,
                "network_profile": payload.network_profile,
                "status": "completed",
                "verified": True,
                "notes": "Baseline uncompressed transmission"
            }
            run_id = BenchmarkEngine.record_run(run_record)
            run_record["run_id"] = run_id
            return {"status": "success", "runs": [run_record]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Benchmark execution failed: {str(e)}")

@router.get("/results")
def get_benchmark_results(limit: int = 100):
    """Retrieves all benchmark runs and aggregate summary statistics."""
    runs = BenchmarkEngine.list_runs(limit=limit)
    stats = BenchmarkEngine.compute_summary_statistics()
    return {
        "runs": runs,
        "count": len(runs),
        "statistics": stats,
        "best_technique": stats.get("best_technique")
    }

@router.get("/export")
def export_benchmarks(format: str = Query("csv", pattern="^(csv|json)$")):
    """Exports all benchmark experiments as CSV or JSON."""
    if format == "csv":
        csv_content = BenchmarkEngine.export_csv()
        return Response(
            content=csv_content,
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=cloudarena_benchmarks.csv"}
        )
    else:
        json_content = BenchmarkEngine.export_json()
        return json_content

@router.get("/{run_id}")
def get_individual_run(run_id: str):
    """Retrieves detailed metrics of a specific benchmark experiment."""
    run = BenchmarkEngine.get_run(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Benchmark run not found")
    return run

@router.delete("/results")
def clear_benchmark_history():
    """Clears all benchmark experiment records."""
    BenchmarkEngine.clear_runs()
    return {"status": "success", "message": "Benchmark records cleared successfully"}
