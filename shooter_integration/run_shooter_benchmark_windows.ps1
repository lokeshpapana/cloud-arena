# PowerShell script for Windows: 8-Player Shooter Compression Benchmark
# Captures state from monitor database and runs CloudArena compression tests

param(
    [string]$MonitorDB = "..\project\thin_client\thin_client\monitor\cloud_arena_monitor.db",
    [string]$OutputDir = "results_shooter_8p_202612",
    [int]$Trials = 5,
    [int]$Warmup = 2,
    [string]$SessionID = "",
    [switch]$Live = $false,
    [int]$LiveDuration = 180
)

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "CloudArena Shooter Compression Benchmark" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check Python
Write-Host "[1/5] Checking Python..." -ForegroundColor Yellow
$pythonCmd = Get-Command python -ErrorAction SilentlyContinue
if (-not $pythonCmd) {
    Write-Host "ERROR: Python not found in PATH" -ForegroundColor Red
    exit 1
}

$pythonVersion = python --version 2>&1
Write-Host "      Found: $pythonVersion" -ForegroundColor Green

# Check required libraries
Write-Host ""
Write-Host "[2/5] Checking dependencies..." -ForegroundColor Yellow
$requiredLibs = @("numpy", "zstandard", "lz4")
foreach ($lib in $requiredLibs) {
    $check = python -c "import $lib; print($lib.__version__)" 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "      $lib : $check" -ForegroundColor Green
    } else {
        Write-Host "      $lib : MISSING" -ForegroundColor Red
        Write-Host "      Install with: pip install $lib" -ForegroundColor Yellow
        exit 1
    }
}

# Create output directory
Write-Host ""
Write-Host "[3/5] Creating output directory..." -ForegroundColor Yellow
if (-not (Test-Path $OutputDir)) {
    New-Item -ItemType Directory -Path $OutputDir | Out-Null
    Write-Host "      Created: $OutputDir" -ForegroundColor Green
} else {
    Write-Host "      Exists: $OutputDir" -ForegroundColor Green
}

# Step 1: Capture state trace
Write-Host ""
Write-Host "[4/5] Capturing state trace..." -ForegroundColor Yellow

$traceFile = "$OutputDir\trace_$(Get-Date -Format 'yyyyMMdd_HHmmss').jsonl"

if ($Live) {
    Write-Host "      Mode: Live capture from WebSocket" -ForegroundColor Cyan
    Write-Host "      Duration: $LiveDuration seconds" -ForegroundColor Cyan
    
    # Optional: Check if websockets is installed
    $wsCheck = python -c "import websockets" 2>&1
    if ($LASTEXITCODE -ne 0) {
        Write-Host "      WARNING: websockets library not installed" -ForegroundColor Yellow
        Write-Host "      Install with: pip install websockets" -ForegroundColor Yellow
        Write-Host "      Falling back to database mode..." -ForegroundColor Yellow
        $Live = $false
    } else {
        python state_logger.py --live ws://localhost:8901/ws --output $traceFile --duration $LiveDuration
    }
}

if (-not $Live) {
    Write-Host "      Mode: Database extraction" -ForegroundColor Cyan
    Write-Host "      Database: $MonitorDB" -ForegroundColor Cyan
    
    if (-not (Test-Path $MonitorDB)) {
        Write-Host "      ERROR: Database not found: $MonitorDB" -ForegroundColor Red
        Write-Host "      Make sure the monitor has recorded at least one session." -ForegroundColor Yellow
        exit 1
    }
    
    if ($SessionID -ne "") {
        Write-Host "      Session ID: $SessionID" -ForegroundColor Cyan
        python state_logger.py --db $MonitorDB --session $SessionID --output $traceFile
    } else {
        Write-Host "      Session ID: (latest)" -ForegroundColor Cyan
        python state_logger.py --db $MonitorDB --output $traceFile
    }
}

if ($LASTEXITCODE -ne 0) {
    Write-Host "      ERROR: State logging failed" -ForegroundColor Red
    exit 1
}

if (-not (Test-Path $traceFile)) {
    Write-Host "      ERROR: Trace file not created: $traceFile" -ForegroundColor Red
    exit 1
}

$traceSize = (Get-Item $traceFile).Length
Write-Host "      SUCCESS: $traceFile ($([math]::Round($traceSize/1KB, 2)) KB)" -ForegroundColor Green

# Step 2: Run compression benchmark
Write-Host ""
Write-Host "[5/5] Running compression benchmark..." -ForegroundColor Yellow
Write-Host "      Trials: $Trials + $Warmup warmup" -ForegroundColor Cyan
Write-Host "      Techniques: Baseline, Zstandard, LZ4, Delta+Zstd, Delta+LZ4, Quant4+Zstd" -ForegroundColor Cyan
Write-Host ""

python benchmark_replay.py --trace $traceFile --output $OutputDir --trials $Trials --warmup $Warmup

if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "ERROR: Benchmark failed" -ForegroundColor Red
    exit 1
}

# Success summary
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "BENCHMARK COMPLETE" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Output files:" -ForegroundColor Yellow
Write-Host "  - Trace: $traceFile" -ForegroundColor White
Write-Host "  - Results: $OutputDir\shooter_compression_results.csv" -ForegroundColor White
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "  1. Review results: $OutputDir\shooter_compression_results.csv" -ForegroundColor White
Write-Host "  2. Compare with CloudArena paper data: research_audit_output\experimental_results\" -ForegroundColor White
Write-Host "  3. Run multiple trials: Increase -Trials parameter for statistical significance" -ForegroundColor White
Write-Host ""
Write-Host "To run again with different parameters:" -ForegroundColor Yellow
Write-Host "  .\run_shooter_benchmark_windows.ps1 -Trials 10 -Warmup 3" -ForegroundColor White
Write-Host "  .\run_shooter_benchmark_windows.ps1 -Live -LiveDuration 300" -ForegroundColor White
Write-Host ""
