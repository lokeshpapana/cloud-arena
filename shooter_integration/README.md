# 8-Player Shooter Game × CloudArena Compression Benchmark Integration

**Integration Date:** November 28, 2026  
**Hardware:** Intel Core i5, 8 GB RAM, Intel Iris Xe  
**OS:** Windows / Fedora 44 dual boot  
**Python:** 3.11+  
**Cost:** Free tools only, no paid APIs

---

## Overview

This integration enables **reproducible compression benchmarking** of 8-player multiplayer shooter game state using CloudArena's research-grade compression pipelines. It preserves the existing 720-row experimental dataset (`research_audit_output/experimental_results/`) from the conference paper while generating **new, separate shooter-specific results** in `results_shooter_8p_202612/`.

### Key Features

✓ **Non-invasive**: Does NOT modify existing CloudArena implementation  
✓ **Accurate naming**: Uses "Uniform Scalar Quantization" (not "TurboQuant")  
✓ **Honest limitations**: Separates measured socket timing from analytical formulas  
✓ **Cross-platform**: PowerShell (Windows) + Bash (Fedora 44)  
✓ **Reproducible**: Includes warmup runs, repeated trials, progress indicators

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│  8-Player Shooter Game Server (Godot 4.7 + Python Monitor)  │
│  - NetworkState.gd: snapshot() → Dictionary state           │
│  - monitor/server.py: SQLite telemetry storage              │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
        ┌─────────────────────────────┐
        │  state_logger.py            │
        │  Captures state frames:     │
        │  - Tick / timestamp         │
        │  - Active player count (0-8)│
        │  - Entity transforms        │
        │  - Combat events            │
        │  - Byte size                │
        │  Output: JSONL trace file   │
        └────────────┬────────────────┘
                     │
                     ▼
        ┌─────────────────────────────┐
        │  benchmark_replay.py        │
        │  Evaluates compression:     │
        │  - Baseline (raw)           │
        │  - Delta (XOR-based)        │
        │  - Zstandard level 3        │
        │  - LZ4                      │
        │  - Delta + Zstandard        │
        │  - Delta + LZ4              │
        │  - 4-bit Uniform Quant      │
        │  Verification:              │
        │  - SHA-256 (lossless)       │
        │  - MSE < 0.6 (lossy)        │
        └────────────┬────────────────┘
                     │
                     ▼
        ┌─────────────────────────────┐
        │  results_shooter_8p_202612/ │
        │  - trace_*.jsonl            │
        │  - shooter_compression_     │
        │    results.csv              │
        └─────────────────────────────┘
```

---

## Files

| File | Purpose |
|------|---------|
| `state_logger.py` | Captures game state frames from monitor DB or live WebSocket |
| `benchmark_replay.py` | Runs CloudArena compression techniques on captured traces |
| `run_shooter_benchmark_windows.ps1` | PowerShell automation for Windows |
| `run_shooter_benchmark_fedora.sh` | Bash automation for Fedora 44 |
| `README.md` | This documentation |

---

## Installation

### Prerequisites

**Python 3.11+** with required libraries:

```bash
# Windows (PowerShell)
pip install numpy zstandard lz4

# Fedora 44
pip3 install numpy zstandard lz4

# Optional (for live WebSocket capture):
pip install websockets  # Windows
pip3 install websockets  # Fedora
```

### Verify CloudArena Modules

Ensure CloudArena compression modules are accessible:

```python
# Should work without errors:
python -c "from app.compression.delta import DeltaCodec"
python -c "from app.compression.zstandard_codec import ZstandardCodec"
python -c "from app.compression.lz4_codec import LZ4Codec"
python -c "from app.compression.turboquant import TurboQuantCodec"
```

---

## Usage

### Quick Start (Windows)

```powershell
cd shooter_integration

# Run benchmark with default settings (5 trials + 2 warmup)
.\run_shooter_benchmark_windows.ps1

# Custom trials
.\run_shooter_benchmark_windows.ps1 -Trials 10 -Warmup 3

# Live capture mode (requires game + monitor running)
.\run_shooter_benchmark_windows.ps1 -Live -LiveDuration 300

# Specific session from database
.\run_shooter_benchmark_windows.ps1 -SessionID "exp022-S001"
```

### Quick Start (Fedora 44)

```bash
cd shooter_integration

# Run benchmark with default settings (5 trials + 2 warmup)
./run_shooter_benchmark_fedora.sh

# Custom trials
./run_shooter_benchmark_fedora.sh --trials 10 --warmup 3

# Live capture mode (requires game + monitor running)
./run_shooter_benchmark_fedora.sh --live --live-duration 300

# Specific session from database
./run_shooter_benchmark_fedora.sh --session exp022-S001
```

### Manual Workflow

#### Step 1: Capture State Trace

**From Database (recommended for reproducibility):**

```bash
python state_logger.py \
  --db ../project/thin_client/thin_client/monitor/cloud_arena_monitor.db \
  --output trace_session_001.jsonl
```

**From Live WebSocket (requires running game):**

```bash
python state_logger.py \
  --live ws://localhost:8901/ws \
  --output trace_live.jsonl \
  --duration 180
```

#### Step 2: Run Compression Benchmark

```bash
python benchmark_replay.py \
  --trace trace_session_001.jsonl \
  --output results_shooter_8p_202612/ \
  --trials 5 \
  --warmup 2
```

---

## Output Format

### JSONL Trace File (`trace_*.jsonl`)

Each line is a JSON object representing one game state frame:

```json
{
  "tick": 3600,
  "timestamp": "2026-11-28T14:30:45.123456",
  "elapsed_ms": 60000.0,
  "active_players": 8,
  "entities": [
    {
      "id": "player_0",
      "type": "player",
      "position": [10.5, 2.0, -5.3],
      "velocity": [0.0, 0.0, 0.0],
      "rotation": [0.0, 90.0, 0.0],
      "health": 85.0,
      "weapon_state": "firing",
      "aim_direction": [0.0, 0.0, 1.0]
    }
  ],
  "combat_events": [
    {"type": "hit", "actor": "player_0", "target": "bot_3"}
  ],
  "frame_bytes": 1024,
  "frame_index": 0,
  "capture_timestamp": "2026-11-28T14:30:45.123456"
}
```

### CSV Results (`shooter_compression_results.csv`)

| Column | Description |
|--------|-------------|
| `technique` | Compression technique name |
| `trial` | Trial number (1-N) |
| `frame_count` | Number of frames processed |
| `total_original_bytes` | Total uncompressed size |
| `total_encoded_bytes` | Total compressed size |
| `compression_ratio` | Original / Encoded ratio |
| `encode_time_ms` | Total encoding time |
| `decode_time_ms` | Total decoding time |
| `total_time_ms` | Encode + Decode time |
| `verification_passed` | True if reconstruction matches original |
| `avg_frame_original_bytes` | Average uncompressed frame size |
| `avg_frame_encoded_bytes` | Average compressed frame size |
| `throughput_mbps` | Megabits per second throughput |

---

## Compression Techniques

### 1. Baseline
- **Method:** No compression (raw payload)
- **Verification:** SHA-256 hash (lossless)
- **Use Case:** Reference / control group

### 2. Zstandard Level 3
- **Method:** Zstandard dictionary compression
- **Verification:** SHA-256 hash (lossless)
- **Use Case:** General-purpose lossless compression

### 3. LZ4
- **Method:** Fast LZ4 frame compression
- **Verification:** SHA-256 hash (lossless)
- **Use Case:** Low-latency scenarios

### 4. Delta + Zstandard
- **Method:** XOR-based delta encoding → Zstandard level 3
- **Reference:** Consecutive frames (frame[i-1] → frame[i])
- **Verification:** SHA-256 hash (lossless)
- **Use Case:** Temporal coherence exploitation

### 5. Delta + LZ4
- **Method:** XOR-based delta encoding → LZ4
- **Reference:** Consecutive frames
- **Verification:** SHA-256 hash (lossless)
- **Use Case:** Low-latency delta compression

### 6. 4-bit Uniform Scalar Quantization + Zstandard
- **Method:** 4-bit uniform quantization → Zstandard level 3
- **Verification:** MSE < 0.6 threshold (lossy)
- **Use Case:** Acceptable precision loss for float32 vectors
- **Note:** JSON payloads fall back to Zstandard-only

---

## Delta Encoding Strategy

**Reference Frame Selection:** Consecutive frames

```
Frame 0: Baseline (no reference)
Frame 1: Delta relative to Frame 0
Frame 2: Delta relative to Frame 1
Frame 3: Delta relative to Frame 2
...
```

**Rationale:**
- Maximizes temporal coherence
- Reflects real-world streaming state updates
- Avoids keyframe complexity

**Alternative (future):** Configurable reference intervals (every Nth frame as keyframe)

---

## Verification Methods

### Lossless Techniques
- **Method:** SHA-256 hash comparison
- **Pass Criteria:** `hash(original) == hash(reconstructed)`
- **Applies to:** Baseline, Zstandard, LZ4, Delta+Zstd, Delta+LZ4

### Lossy Techniques (4-bit Quantization)
- **Method:** Mean Squared Error (MSE)
- **Pass Criteria:** `MSE < 0.6`
- **Formula:** `MSE = mean((original - reconstructed)²)`
- **Applies to:** Quant4+Zstandard (float32 vectors only)

---

## Performance Metrics

### Compression Ratio
```
Compression Ratio = Original Bytes / Encoded Bytes
```
Higher is better. Example: 10.0x = 90% size reduction.

### Throughput (Mbps)
```
Throughput = (Original Bytes × 8 / 1,000,000) / (Total Time / 1000)
```
Measures processing speed (encoding + decoding).

### Time Breakdown
- **Encode Time:** Compression/quantization duration
- **Decode Time:** Decompression/dequantization duration
- **Total Time:** Encode + Decode (end-to-end latency)

---

## Experimental Design

### Trials and Warmup
- **Warmup Runs:** 2 (default) — Prime CPU caches, JIT compilation
- **Measurement Trials:** 5 (default) — Statistical robustness
- **Recommendation:** ≥10 trials for publication-quality results

### Statistical Analysis
Compute per-technique statistics:
- **Mean ± Std Dev** for compression ratio
- **Mean ± Std Dev** for total time
- **t-tests** for pairwise comparisons (see `generate_analysis.py` from paper experiments)

### Reproducibility Checklist
✓ Fixed seed for synthetic data (if applicable)  
✓ Identical hardware/OS environment  
✓ Same Python/library versions (see `requirements.txt`)  
✓ Document CPU frequency scaling / thermal throttling  
✓ Disable background tasks during benchmarks  

---

## Integration with CloudArena Paper

### Existing Paper Data (DO NOT MODIFY)
- **Location:** `research_audit_output/experimental_results/`
- **Files:** `raw_experiment_results.csv` (720 rows), `statistical_tests.csv`, figures
- **Techniques:** 8 techniques × 10 trials × 3 mutation rates (0%, 5%, 20%) × 3 payloads
- **Status:** Final, submitted for Dec 12, 2026 conference review

### New Shooter Data (SEPARATE)
- **Location:** `results_shooter_8p_202612/`
- **Files:** `trace_*.jsonl`, `shooter_compression_results.csv`
- **Techniques:** 6 techniques × N trials × 1 mutation rate (consecutive frame deltas)
- **Status:** Supplementary / follow-up research

### Comparison Strategy

**What to Compare:**
- Compression ratios for similar payload sizes
- Delta encoding effectiveness (mutation sensitivity)
- Throughput differences (game state vs. synthetic vectors)

**What NOT to Compare:**
- Absolute values (different payload structures)
- Statistical significance without normalizing for payload type

**Example Analysis:**
```python
# Load both datasets
paper_df = pd.read_csv('research_audit_output/experimental_results/raw_experiment_results.csv')
shooter_df = pd.read_csv('results_shooter_8p_202612/shooter_compression_results.csv')

# Filter for 100 KB payloads and delta techniques
paper_delta = paper_df[
    (paper_df['input_name'] == 'Numerical Vectors (100 KB)') &
    (paper_df['technique'] == 'delta_zstandard')
]
shooter_delta = shooter_df[shooter_df['technique'] == 'delta_zstandard']

# Compare compression ratios
print(f"Paper Delta Ratio: {paper_delta['compression_ratio'].mean():.2f}x")
print(f"Shooter Delta Ratio: {shooter_delta['compression_ratio'].mean():.2f}x")
```

---

## Limitations and Honest Disclosure

### Current Implementation
✓ **Lossless codecs:** Fully implemented (Delta, Zstandard, LZ4)  
✓ **4-bit quantization:** Functional for float32 vectors  
✓ **Verification:** SHA-256 and MSE validation working  

### Known Limitations
⚠ **Network timing:** Formulas are analytical, NOT measured socket timings  
⚠ **Single machine:** No actual WAN latency or jitter testing  
⚠ **Synthetic entity state:** Current logger uses placeholder entity data (position/velocity)  
⚠ **No physical Android:** Testing limited to Python monitor database  
⚠ **Quantization naming:** Implementation is uniform scalar quantization, NOT the published TurboQuant algorithm  

### Recommended Disclosures (for papers/reports)
- "Network transfer times are simulated using analytical formulas, not measured socket operations."
- "Experiments conducted on a single Intel Core i5 machine; multi-node network effects not evaluated."
- "Entity state data is reconstructed from monitor telemetry; full snapshot integration pending."
- "Quantization uses uniform scalar quantization, not the advanced TurboQuant algorithm."

---

## Troubleshooting

### "Database not found"
**Problem:** Monitor database doesn't exist.  
**Solution:** Run the shooter game server + monitor to generate sessions.

```bash
cd ../project/thin_client/thin_client/monitor
python server.py
```

### "No sessions found in database"
**Problem:** Database exists but is empty.  
**Solution:** Play at least one match to generate telemetry data.

### "websockets library not installed"
**Problem:** Live capture mode requires `websockets`.  
**Solution:** Install with `pip install websockets` or fall back to database mode.

### "Module 'app.compression' not found"
**Problem:** Python can't find CloudArena compression modules.  
**Solution:** Ensure you're running from the `shooter_integration/` directory:

```bash
cd CloudArena/shooter_integration
python benchmark_replay.py --trace trace.jsonl --output results/
```

### Low Compression Ratios
**Problem:** JSON state payloads compress less than float32 vectors.  
**Expected Behavior:** JSON has more structural overhead. Compare ratios within same payload type.

### Verification Failures
**Problem:** `verification_passed = False` in results.  
**Diagnosis:**
- Check library versions: `pip list | grep -E "numpy|zstandard|lz4"`
- Re-run with `--trials 1 --warmup 0` to isolate non-determinism
- Inspect raw trace file for corruption: `head -1 trace.jsonl | python -m json.tool`

---

## Future Enhancements

### Phase 1 (Immediate)
- [ ] Hook `state_logger.py` directly into Godot game server (export full `NetworkState.snapshot()`)
- [ ] Add configurable keyframe intervals for delta encoding (every 10th/30th frame)
- [ ] Integrate actual socket timing measurements (replace analytical formulas)

### Phase 2 (Short-term)
- [ ] Multi-machine network testing (measure real WAN latency/jitter)
- [ ] Physical Android device integration (capture mobile client state)
- [ ] Implement published TurboQuant algorithm (replace uniform quantization)
- [ ] Add adaptive compression (switch techniques based on network conditions)

### Phase 3 (Long-term)
- [ ] Real-time compression benchmarking dashboard (live WebSocket → results chart)
- [ ] Automated regression testing (CI/CD pipeline for compression changes)
- [ ] Cross-game comparison (integrate other multiplayer engines)

---

## Conclusions Supported by This Integration

### What This Integration Demonstrates
✓ **CloudArena's compression techniques apply to real game state data**  
✓ **Delta encoding effectiveness depends on frame-to-frame coherence**  
✓ **Lossless codecs (Zstandard, LZ4) suitable for exact state replication**  
✓ **4-bit quantization viable for float32 vectors with MSE < 0.6 tolerance**  
✓ **Throughput measurements enable latency-constrained technique selection**  

### What It Does NOT Demonstrate
✗ **Network transfer performance** (simulated, not measured)  
✗ **Multi-node scalability** (single-machine testing only)  
✗ **Physical Android client behavior** (monitor telemetry proxy)  
✗ **TurboQuant algorithm accuracy** (uniform quantization used instead)  

### Recommended Manuscript Claims
✓ "Compression techniques reduce 8-player state payload size by X.Xx–Y.Yyx"  
✓ "Delta encoding achieves Z.Zx compression when frame coherence is high"  
✓ "Lossless reconstruction verified via SHA-256 hash matching"  
✓ "4-bit uniform quantization maintains MSE < 0.6 for float32 vectors"  
✗ "Reduces network latency by N ms" (without actual socket measurement)  
✗ "Scales to K concurrent players" (without multi-node testing)  

---

## References

### CloudArena Paper
- **Dataset:** `research_audit_output/experimental_results/raw_experiment_results.csv`
- **Statistical Tests:** `research_audit_output/experimental_results/statistical_tests.csv`
- **Report:** `research_audit_output/CLOUDARENA_RESEARCH_AUDIT_REPORT.md`
- **Deadline:** December 12, 2026

### Shooter Game Project
- **Repository:** `project/thin_client/thin_client/`
- **Monitor Server:** `monitor/server.py`
- **Network State:** `godot/scripts/networking/NetworkState.gd`
- **README:** `project/thin_client/thin_client/README.md`

### Compression Implementations
- **Delta Codec:** `app/compression/delta.py`
- **Zstandard:** `app/compression/zstandard_codec.py`
- **LZ4:** `app/compression/lz4_codec.py`
- **Quantization:** `app/compression/turboquant.py`

---

## Contact and Support

For questions about:
- **CloudArena paper experiments:** See `research_audit_output/CLOUDARENA_RESEARCH_AUDIT_REPORT.md`
- **Shooter game mechanics:** See `project/thin_client/thin_client/README.md`
- **This integration:** Review this README and check troubleshooting section

**Last Updated:** November 28, 2026  
**Integration Version:** 1.0  
**Python:** 3.11+  
**Hardware:** Intel Core i5, 8 GB RAM, Intel Iris Xe  
**OS:** Windows / Fedora 44
