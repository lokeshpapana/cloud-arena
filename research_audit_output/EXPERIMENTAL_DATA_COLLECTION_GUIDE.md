# Experimental Data Collection Guide
## CloudArena Research Paper Preparation

**Target Deadline:** December 12, 2026  
**Data Collection Target:** December 1, 2026  
**Time Required:** 4-6 hours

---

## Overview

This guide provides step-by-step instructions for generating the experimental data required for the conference paper Results section.

---

## Step 1: Start CloudArena Server

**Command:**
```bash
cd "c:\Users\lokes\OneDrive\Documents\Custom Office Templates\CloudArena"
python run.py --host 0.0.0.0 --port 8081
```

**Expected Output:**
```
========================================================================
 ⚡ CLOUD ARENA — LOCAL DEVICE COMMUNICATION & RESEARCH PLATFORM ⚡ 
========================================================================
 Local Host IP Address  : 172.29.25.111
 Server Listening On    : 0.0.0.0:8081
 Mobile / Device Access : http://172.29.25.111:8081
========================================================================
Starting CloudArena server (Press Ctrl+C to terminate)...
INFO:     Uvicorn running on http://0.0.0.0:8081
```

---

## Step 2: Access Web Dashboard

**URL:** `http://localhost:8081`

**Expected Interface:**
- Transfers Tab
- Benchmarks Tab
- Monitoring Tab
- Devices Tab

---

## Step 3: Clear Previous Benchmark Data (Optional)

**Purpose:** Start with clean slate for reproducible experiments

**Method 1: Via API**
```bash
curl -X POST http://localhost:8081/api/benchmark/clear
```

**Method 2: Via Web Dashboard**
- Navigate to Benchmarks tab
- Click "Clear All Runs" button (if available)

**Method 3: Direct Database**
```bash
sqlite3 data/cloudarena.db "DELETE FROM benchmark_runs;"
```

---

## Step 4: Run Baseline Benchmarks

**Purpose:** Establish baseline (no compression) performance for all network profiles

### Test Configuration:

**Payloads:**
1. `vector_state_100k` — 100 KB numerical vectors
2. `json_state_100k` — 100 KB JSON game packets
3. `vector_state_1mb` — 1 MB numerical vectors
4. `text_log_1mb` — 1 MB text log
5. `binary_mesh_5mb` — 5 MB binary mesh

**Network Profiles:**
1. `unrestricted` — Local I/O speed (~3200 Mbps)
2. `high` — 20 Mbps, 10 ms latency
3. `medium` — 10 Mbps, 25 ms latency
4. `low` — 5 Mbps, 50 ms latency, 1% loss
5. `very_low` — 1 Mbps, 120 ms latency, 3% loss

**Trials per Configuration:** n = 10 (minimum)

### API Endpoint:

```bash
POST /api/benchmark/baseline
```

**Request Body:**
```json
{
  "input_key": "vector_state_100k",
  "network_profile": "low"
}
```

**Example curl command:**
```bash
curl -X POST http://localhost:8081/api/benchmark/baseline \
  -H "Content-Type: application/json" \
  -d '{"input_key": "vector_state_100k", "network_profile": "low"}'
```

### Automated Baseline Script:

**Save as `run_baseline_benchmarks.py`:**

```python
import requests
import time

BASE_URL = "http://localhost:8081"

payloads = [
    "vector_state_100k",
    "json_state_100k",
    "vector_state_1mb",
    "text_log_1mb",
    "binary_mesh_5mb"
]

profiles = [
    "unrestricted",
    "high",
    "medium",
    "low",
    "very_low"
]

trials = 10

print("Starting baseline benchmarks...")
print(f"Total runs: {len(payloads)} × {len(profiles)} × {trials} = {len(payloads) * len(profiles) * trials}")

for payload in payloads:
    for profile in profiles:
        for trial in range(trials):
            print(f"Running: {payload} | {profile} | Trial {trial+1}/{trials}")
            
            response = requests.post(
                f"{BASE_URL}/api/benchmark/baseline",
                json={"input_key": payload, "network_profile": profile}
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"  ✓ Total time: {result['total_time_ms']} ms")
            else:
                print(f"  ✗ Error: {response.status_code}")
            
            time.sleep(0.5)  # Brief pause between runs

print("\nBaseline benchmarks complete!")
```

**Run:**
```bash
python run_baseline_benchmarks.py
```

---

## Step 5: Run Compression Technique Benchmarks

**Purpose:** Evaluate all compression techniques against baseline

### Compression Techniques to Test:

1. `delta` — XOR delta encoding
2. `zstandard` — Zstd level 3
3. `lz4` — LZ4 frame
4. `quant_4bit` — 4-bit quantization
5. `quant_2bit` — 2-bit quantization
6. `delta_zstandard` — Delta + Zstd
7. `delta_lz4` — Delta + LZ4
8. `quant_zstandard` — 2-bit quant + Zstd
9. `quant_lz4` — 2-bit quant + LZ4
10. `adaptive` — Adaptive selection

### API Endpoint:

```bash
POST /api/benchmark/compression
```

**Request Body:**
```json
{
  "technique": "delta_zstandard",
  "input_key": "vector_state_100k",
  "network_profile": "low"
}
```

### Automated Compression Script:

**Save as `run_compression_benchmarks.py`:**

```python
import requests
import time

BASE_URL = "http://localhost:8081"

techniques = [
    "delta",
    "zstandard",
    "lz4",
    "quant_4bit",
    "quant_2bit",
    "delta_zstandard",
    "delta_lz4",
    "quant_zstandard",
    "quant_lz4",
    "adaptive"
]

payloads = [
    "vector_state_100k",
    "json_state_100k",
    "vector_state_1mb"
]

profiles = [
    "unrestricted",
    "high",
    "low",
    "very_low"
]

trials = 10

print("Starting compression benchmarks...")
print(f"Total runs: {len(techniques)} × {len(payloads)} × {len(profiles)} × {trials}")

for technique in techniques:
    for payload in payloads:
        for profile in profiles:
            # Skip incompatible combinations
            if "quant" in technique and "json" in payload:
                print(f"Skipping: {technique} | {payload} (incompatible)")
                continue
            
            for trial in range(trials):
                print(f"Running: {technique} | {payload} | {profile} | Trial {trial+1}/{trials}")
                
                response = requests.post(
                    f"{BASE_URL}/api/benchmark/compression",
                    json={
                        "technique": technique,
                        "input_key": payload,
                        "network_profile": profile
                    }
                )
                
                if response.status_code == 200:
                    result = response.json()
                    print(f"  ✓ Ratio: {result['compression_ratio']}x | Time saved: {result['saving_percentage']}%")
                else:
                    print(f"  ✗ Error: {response.status_code}")
                
                time.sleep(0.5)

print("\nCompression benchmarks complete!")
```

**Run:**
```bash
python run_compression_benchmarks.py
```

**Estimated Time:** 2-3 hours

---

## Step 6: Export Data

### Method 1: CSV Export (via API)

```bash
curl http://localhost:8081/api/benchmark/export/csv > data/results/experiment_2026-11-28.csv
```

### Method 2: JSON Export (via API)

```bash
curl http://localhost:8081/api/benchmark/export/json > data/results/experiment_2026-11-28.json
```

### Method 3: Web Dashboard

- Navigate to Benchmarks tab
- Click "Export CSV" button
- Save file to `data/results/`

---

## Step 7: Verify Data Quality

**Check CSV structure:**
```bash
head data/results/experiment_2026-11-28.csv
```

**Expected Columns:**
```
run_id,timestamp,technique,input_name,original_size,encoded_size,compression_ratio,
decision_time_ms,encoding_time_ms,transfer_time_ms,decoding_time_ms,total_time_ms,
time_saved_ms,saving_percentage,cpu_percent,ram_mb,reconstruction_error,is_lossy,
network_profile,verified
```

**Check row count:**
```bash
wc -l data/results/experiment_2026-11-28.csv
```

**Expected:** ~300-500 rows (depending on configuration)

---

## Step 8: Statistical Analysis

**Save as `analyze_results.py`:**

```python
import pandas as pd
import numpy as np
from scipy import stats
import matplotlib.pyplot as plt

# Load data
df = pd.read_csv('data/results/experiment_2026-11-28.csv')

# Filter to 100 KB vectors on 5 Mbps profile for paper table
df_paper = df[
    (df['input_name'].str.contains('100k')) &
    (df['network_profile'] == 'low')
]

# Group by technique
grouped = df_paper.groupby('technique').agg({
    'original_size': 'first',
    'encoded_size': 'mean',
    'compression_ratio': 'mean',
    'decision_time_ms': 'mean',
    'encoding_time_ms': 'mean',
    'transfer_time_ms': 'mean',
    'decoding_time_ms': 'mean',
    'total_time_ms': ['mean', 'std'],
    'saving_percentage': ['mean', 'std'],
    'reconstruction_error': 'mean',
    'verified': 'all'
})

print("=== PAPER TABLE DATA ===")
print(grouped)

# Statistical significance tests
techniques = df_paper['technique'].unique()
baseline_times = df_paper[df_paper['technique'] == 'baseline']['total_time_ms']

print("\n=== T-TEST RESULTS (vs Baseline) ===")
for tech in techniques:
    if tech == 'baseline':
        continue
    tech_times = df_paper[df_paper['technique'] == tech]['total_time_ms']
    t_stat, p_value = stats.ttest_ind(baseline_times, tech_times)
    print(f"{tech:25s} | t={t_stat:7.3f} | p={p_value:.4f} | {'***' if p_value < 0.001 else '**' if p_value < 0.01 else '*' if p_value < 0.05 else 'ns'}")

# Generate figures
fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# Figure 1: Total time by technique
ax = axes[0, 0]
df_paper.boxplot(column='total_time_ms', by='technique', ax=ax)
ax.set_title('Total Time by Technique')
ax.set_xlabel('Technique')
ax.set_ylabel('Total Time (ms)')

# Figure 2: Compression ratio vs time saved
ax = axes[0, 1]
scatter_data = df_paper.groupby('technique').agg({
    'compression_ratio': 'mean',
    'saving_percentage': 'mean'
}).reset_index()
ax.scatter(scatter_data['compression_ratio'], scatter_data['saving_percentage'])
for idx, row in scatter_data.iterrows():
    ax.annotate(row['technique'], (row['compression_ratio'], row['saving_percentage']))
ax.set_xlabel('Compression Ratio')
ax.set_ylabel('Time Saved (%)')
ax.set_title('Compression Ratio vs Time Savings')

# Figure 3: Time breakdown
ax = axes[1, 0]
time_cols = ['decision_time_ms', 'encoding_time_ms', 'transfer_time_ms', 'decoding_time_ms']
stacked_data = df_paper.groupby('technique')[time_cols].mean()
stacked_data.plot(kind='bar', stacked=True, ax=ax)
ax.set_title('Time Breakdown by Technique')
ax.set_ylabel('Time (ms)')
ax.legend(title='Stage')

# Figure 4: Network profile impact
ax = axes[1, 1]
profile_data = df.groupby(['technique', 'network_profile'])['saving_percentage'].mean().unstack()
profile_data.T.plot(ax=ax, marker='o')
ax.set_title('Time Savings vs Network Profile')
ax.set_xlabel('Network Profile')
ax.set_ylabel('Time Saved (%)')
ax.legend(title='Technique', bbox_to_anchor=(1.05, 1), loc='upper left')

plt.tight_layout()
plt.savefig('data/results/figures.png', dpi=300, bbox_inches='tight')
print("\n✓ Figures saved to data/results/figures.png")

# Export paper-ready table
grouped.to_csv('data/results/paper_table.csv')
print("✓ Paper table saved to data/results/paper_table.csv")
```

**Run:**
```bash
pip install pandas scipy matplotlib
python analyze_results.py
```

---

## Step 9: Update README with Verified Results

**Replace the unverified table in README.md** with the actual results from `paper_table.csv`

---

## Step 10: Prepare Figures for Paper

**Required Figures:**

1. **Figure 1:** System architecture diagram (create manually or describe in text)
2. **Figure 2:** Bar chart of total time by technique
3. **Figure 3:** Scatter plot of compression ratio vs time saved
4. **Figure 4:** Time breakdown stacked bar chart
5. **Figure 5:** Network profile impact line graph

**Export from `analyze_results.py` or create with visualization tools**

---

## Troubleshooting

### Server Won't Start

**Issue:** Port 8081 already in use  
**Solution:** Change port to 8082 or stop conflicting process

### API Returns 500 Error

**Issue:** Compression technique incompatible with payload type  
**Solution:** Check that quantization techniques only run on float32 vector payloads

### No Data in CSV

**Issue:** Database empty  
**Solution:** Verify benchmarks actually executed, check server logs

### Trials Too Slow

**Issue:** 10 trials per configuration takes too long  
**Solution:** Reduce to n=5 for initial testing, increase to n=10 for final paper data

---

## Checklist for Conference Paper Submission

- [ ] Server running successfully
- [ ] Baseline benchmarks complete (5 payloads × 5 profiles × 10 trials = 250 runs)
- [ ] Compression benchmarks complete (10 techniques × 3 payloads × 4 profiles × 10 trials ≈ 1200 runs)
- [ ] Data exported to CSV
- [ ] Statistical analysis complete (mean, std dev, t-tests)
- [ ] Figures generated (5 figures minimum)
- [ ] Paper-ready table created
- [ ] README table verified or updated
- [ ] All data files backed up

---

## Expected Timeline

| Day | Task | Hours |
|-----|------|-------|
| Nov 29 | Run baseline benchmarks | 1-2 |
| Nov 29-30 | Run compression benchmarks | 2-3 |
| Nov 30 | Export and analyze data | 1-2 |
| Dec 1 | Generate figures | 1 |
| Dec 1 | Update README and documentation | 0.5 |
| Dec 2-11 | Write paper, proofread, format | 20-30 |
| Dec 12 | Submit | — |

**Total Data Collection:** 4-6 hours  
**Total Paper Writing:** 20-30 hours  
**Buffer:** 3-5 days for unexpected issues

---

**End of Experimental Data Collection Guide**
