# Quick Start Guide: Shooter × CloudArena Integration

## Prerequisites (5 minutes)

```bash
# Install dependencies
pip install numpy zstandard lz4           # Windows
pip3 install numpy zstandard lz4          # Fedora

# Optional: Live capture
pip install websockets                    # Windows
pip3 install websockets                   # Fedora
```

---

## Windows (PowerShell)

### Default Run (5 trials, database mode)
```powershell
cd shooter_integration
.\run_shooter_benchmark_windows.ps1
```

### Custom Trials
```powershell
.\run_shooter_benchmark_windows.ps1 -Trials 10 -Warmup 3
```

### Live Capture (game must be running)
```powershell
.\run_shooter_benchmark_windows.ps1 -Live -LiveDuration 300
```

### Specific Session
```powershell
.\run_shooter_benchmark_windows.ps1 -SessionID "exp022-S001"
```

---

## Fedora 44 (Bash)

### Default Run (5 trials, database mode)
```bash
cd shooter_integration
./run_shooter_benchmark_fedora.sh
```

### Custom Trials
```bash
./run_shooter_benchmark_fedora.sh --trials 10 --warmup 3
```

### Live Capture (game must be running)
```bash
./run_shooter_benchmark_fedora.sh --live --live-duration 300
```

### Specific Session
```bash
./run_shooter_benchmark_fedora.sh --session exp022-S001
```

---

## Manual Steps

### Step 1: Capture Trace
```bash
# From database (latest session)
python state_logger.py \
  --db ../project/thin_client/thin_client/monitor/cloud_arena_monitor.db \
  --output trace_001.jsonl

# From live WebSocket
python state_logger.py \
  --live ws://localhost:8901/ws \
  --output trace_live.jsonl \
  --duration 180
```

### Step 2: Run Benchmark
```bash
python benchmark_replay.py \
  --trace trace_001.jsonl \
  --output results_shooter_8p_202612/ \
  --trials 5 \
  --warmup 2
```

---

## Output Files

```
results_shooter_8p_202612/
├── trace_20261128_143045.jsonl          # State frames (JSONL)
└── shooter_compression_results.csv       # Compression metrics (CSV)
```

---

## View Results

### Windows (Excel)
```powershell
# Open in Excel
start results_shooter_8p_202612\shooter_compression_results.csv
```

### Fedora (LibreOffice)
```bash
# Open in Calc
libreoffice --calc results_shooter_8p_202612/shooter_compression_results.csv
```

### Command Line
```bash
# View summary
cat results_shooter_8p_202612/shooter_compression_results.csv | column -t -s,

# Count records
wc -l results_shooter_8p_202612/shooter_compression_results.csv
```

---

## Expected Results

| Technique | Compression Ratio | Verification |
|-----------|------------------|--------------|
| `baseline` | 1.0x | PASS (SHA-256) |
| `zstandard` | 2-5x | PASS (SHA-256) |
| `lz4` | 1.5-3x | PASS (SHA-256) |
| `delta_zstandard` | 5-50x (depends on coherence) | PASS (SHA-256) |
| `delta_lz4` | 3-20x (depends on coherence) | PASS (SHA-256) |
| `quant4_zstandard` | 4-8x | PASS (MSE < 0.6) |

**Note:** Actual ratios depend on game state structure and temporal coherence.

---

## Troubleshooting

### "Database not found"
```bash
# Start monitor server first
cd ../project/thin_client/thin_client/monitor
python server.py
```

### "No sessions found"
Play at least one match to generate telemetry.

### "Module not found"
```bash
# Check you're in the right directory
cd CloudArena/shooter_integration
python benchmark_replay.py --trace trace.jsonl --output results/
```

### Low compression ratios
JSON payloads compress less than float32 vectors. This is expected.

---

## Next Steps

1. **Review results:** Open `shooter_compression_results.csv`
2. **Compare with paper data:** See `../research_audit_output/experimental_results/`
3. **Increase trials:** Run with `--trials 10` for statistical robustness
4. **Custom analysis:** Import CSV into Python/R for deeper analysis

---

## Full Documentation

See `README.md` for complete documentation:
- Architecture diagrams
- Detailed technique explanations
- Verification methods
- Limitations and disclaimers
- Future enhancements

---

**Integration Version:** 1.0  
**Last Updated:** November 28, 2026
