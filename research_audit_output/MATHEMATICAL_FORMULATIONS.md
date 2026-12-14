# CloudArena Mathematical Formulations
## Extracted from Source Code for Research Paper

**Last Updated:** November 28, 2026  
**Purpose:** Complete mathematical reference for conference paper Methodology section

---

## 1. COMPRESSION METRICS

### 1.1 Compression Ratio

**Code Reference:** `app/services/adaptive_engine.py` line 147

```python
compression_ratio = round(orig_size / max(1, encoded_size), 2)
```

**Formula:**
```
CR = S_original / S_encoded

where:
  S_original = original payload size (bytes)
  S_encoded = compressed payload size (bytes)
```

**Interpretation:**
- CR = 1.0 → No compression
- CR > 1.0 → Compression achieved
- CR < 1.0 → Anti-compression (payload grew)
- CR = 15.0 → Payload reduced to 1/15th of original

**Example:**
```
S_original = 100,000 bytes
S_encoded = 6,619 bytes
CR = 100,000 / 6,619 = 15.11
```

---

### 1.2 Data Reduction Percentage

**Code Reference:** Implicit in saving percentage calculation

**Formula:**
```
Reduction% = (1 - S_encoded / S_original) × 100

or equivalently:

Reduction% = (1 - 1/CR) × 100
```

**Example:**
```
CR = 15.11
Reduction% = (1 - 1/15.11) × 100 = 93.38%
```

---

## 2. TIME DECOMPOSITION

### 2.1 Total Time Formula

**Code Reference:** `app/services/adaptive_engine.py` lines 184-186

```python
total_time_ms = round(t_decision_ms + t_encoding_ms + t_transfer_ms + t_decoding_ms, 3)
```

**Formula:**
```
T_total = T_decision + T_encoding + T_transfer + T_decoding

where:
  T_decision   = adaptive selection overhead (ms)
  T_encoding   = compression/encoding time (ms)
  T_transfer   = network transmission time (ms)
  T_decoding   = decompression/decoding time (ms)
```

**Typical Values:**
- T_decision: 0.01 - 0.05 ms (cached: < 0.01 ms)
- T_encoding: 0.1 - 5.0 ms (depends on technique)
- T_transfer: 0.05 - 210 ms (depends on network profile)
- T_decoding: 0.05 - 2.0 ms (depends on technique)

---

### 2.2 Time Savings Calculation

**Code Reference:** `app/services/adaptive_engine.py` lines 185-186

```python
time_saved_ms = round(baseline_time_ms - total_time_ms, 3)
saving_pct = round(((baseline_time_ms - total_time_ms) / max(0.001, baseline_time_ms)) * 100.0, 2)
```

**Formulas:**
```
T_saved = T_baseline - T_total

Saving% = (T_saved / T_baseline) × 100

where:
  T_baseline = transmission time without compression
  T_total    = total time with compression (all stages)
```

**Example:**
```
T_baseline = 210 ms
T_total = 61.43 ms
T_saved = 210 - 61.43 = 148.57 ms
Saving% = (148.57 / 210) × 100 = 70.75%
```

---

### 2.3 Baseline Time

**Formula:**
```
T_baseline = T_decision(≈0) + T_encoding(=0) + T_transfer(raw) + T_decoding(=0)
           ≈ T_transfer(S_original, BW)
```

**Note:** Baseline transmission has no compression, so encoding and decoding times are zero.

---

## 3. NETWORK TRANSMISSION TIME

### 3.1 Simulated Transfer Time

**Code Reference:** `app/services/benchmark_engine.py` lines 68-80

```python
if bw_mbps <= 0.0:
    # Unrestricted: local I/O speed (~3200 Mbps)
    local_speed_mbps = 3200.0
    return max(0.05, (payload_size_bytes * 8) / (local_speed_mbps * 1000.0))
else:
    # Simulated bandwidth
    tx_time_ms = (payload_size_bytes * 8) / (bw_mbps * 1000.0)
    return round(tx_time_ms + latency_ms, 3)
```

**Formula:**
```
T_transfer = (S_payload × 8) / (BW × 1000) + L

where:
  S_payload = payload size (bytes)
  BW        = bandwidth (Mbps)
  L         = latency (ms)
```

**Unit Conversion:**
- Bytes to bits: multiply by 8
- Mbps to Kbps: multiply by 1000
- Result: milliseconds (ms)

**Example Calculation (100 KB at 5 Mbps, 50 ms latency):**
```
S_payload = 100,000 bytes
BW = 5 Mbps
L = 50 ms

T_transfer = (100,000 × 8) / (5 × 1000) + 50
           = 800,000 / 5000 + 50
           = 160 + 50
           = 210 ms
```

**Unrestricted Network (local I/O):**
```
S_payload = 100,000 bytes
BW_local = 3200 Mbps
L = 0 ms

T_transfer = (100,000 × 8) / (3200 × 1000) + 0
           = 800,000 / 3,200,000
           = 0.25 ms
```

**⚠️ WARNING:** This is a **SIMULATED** transfer time based on ideal bandwidth formula. Real network transmission includes:
- TCP/IP overhead
- Packet fragmentation
- Retransmissions
- Kernel buffering
- Socket overhead

**Recommendation for Paper:** Clearly label as "simulated network conditions" or add actual socket timing.

---

## 4. DELTA ENCODING

### 4.1 XOR-Based Delta Computation

**Code Reference:** `app/compression/delta.py` lines 29-30

```python
orig_arr = np.frombuffer(original[:min_len], dtype=np.uint8)
ref_arr = np.frombuffer(reference[:min_len], dtype=np.uint8)
xor_part = np.bitwise_xor(orig_arr, ref_arr).tobytes()
```

**Formula:**
```
Given:
  C = current state (byte array)
  R = reference state (byte array)
  n = min(|C|, |R|)

Delta encoding:
  Δ[i] = C[i] ⊕ R[i]  for i ∈ [0, n)
  Δ[n:] = C[n:]        (tail, if |C| > |R|)

where ⊕ is bitwise XOR
```

---

### 4.2 Delta Reconstruction

**Code Reference:** `app/compression/delta.py` lines 46-48

```python
delta_xor = np.frombuffer(payload[:min_len], dtype=np.uint8)
ref_arr = np.frombuffer(reference[:min_len], dtype=np.uint8)
reconstructed_part = np.bitwise_xor(delta_xor, ref_arr).tobytes()
```

**Formula:**
```
Reconstruction:
  C[i] = Δ[i] ⊕ R[i]  for i ∈ [0, n)
  C[n:] = Δ[n:]       (tail restoration)
```

**XOR Property (Lossless Guarantee):**
```
(A ⊕ B) ⊕ B = A

Proof:
  Δ = C ⊕ R          (encoding)
  C' = Δ ⊕ R          (decoding)
  C' = (C ⊕ R) ⊕ R    (substitution)
  C' = C ⊕ (R ⊕ R)    (associativity)
  C' = C ⊕ 0          (XOR identity)
  C' = C              (exact reconstruction)
```

---

### 4.3 Delta Compression Effectiveness

**Formula (Best Case):**
```
If mutation rate μ < 10%:
  |Δ| ≈ μ × |C| + 14 bytes (header)

Example:
  |C| = 100,000 bytes
  μ = 2%
  |Δ| ≈ 0.02 × 100,000 + 14 = 2,014 bytes
  CR_delta = 100,000 / 2,014 ≈ 49.65x
```

**Formula (Worst Case):**
```
If μ > 90% (highly mutated):
  |Δ| ≈ |C| + 14 bytes (anti-compression)
  CR_delta < 1.0 (payload grew)
```

---

## 5. QUANTIZATION

### 5.1 Uniform Scalar Quantization

**Code Reference:** `app/compression/turboquant.py` lines 41-74

**Quantization Formula:**
```
Given:
  x ∈ ℝⁿ           (original float32 vector)
  b ∈ {2, 4}       (bit width)

Compute:
  x_min = min(x)
  x_max = max(x)
  L = 2^b          (quantization levels: 4 or 16)
  Δ = (x_max - x_min) / (L - 1)  (step size)

Quantize:
  q_i = clip(round((x_i - x_min) / Δ), 0, L-1)

where:
  q_i ∈ {0, 1, ..., L-1}
```

---

### 5.2 Dequantization (Reconstruction)

**Code Reference:** `app/compression/turboquant.py` lines 90-110

**Reconstruction Formula:**
```
x̂_i = x_min + q_i · Δ

where:
  x̂_i = reconstructed value
  q_i = quantized index
  Δ = step size
```

---

### 5.3 Quantization Error (MSE)

**Code Reference:** `app/compression/turboquant.py` line 77

```python
mse = float(np.mean((orig_floats - reconstructed) ** 2))
```

**Formula:**
```
MSE = (1/n) Σᵢ₌₁ⁿ (xᵢ - x̂ᵢ)²

where:
  xᵢ   = original value
  x̂ᵢ   = reconstructed value
  n    = number of elements
```

**Related Metrics:**
```
RMSE = √MSE

Relative Error = ||x - x̂||₂ / ||x||₂

where ||·||₂ is L2 norm (Euclidean distance)
```

---

### 5.4 Quantization Compression Ratio

**Formula (4-bit):**
```
Packing: 2 values per byte
Overhead: 17 bytes (header)

CR_4bit = (n × 4 bytes) / ((n/2) + 17)
        ≈ 8x for large n
```

**Formula (2-bit):**
```
Packing: 4 values per byte
Overhead: 17 bytes (header)

CR_2bit = (n × 4 bytes) / ((n/4) + 17)
        ≈ 16x for large n
```

**Example (25,000 floats = 100 KB):**
```
4-bit:
  Original: 25,000 × 4 = 100,000 bytes
  Encoded: 25,000 / 2 + 17 = 12,517 bytes
  CR = 100,000 / 12,517 = 7.99x
  
2-bit:
  Original: 25,000 × 4 = 100,000 bytes
  Encoded: 25,000 / 4 + 17 = 6,267 bytes
  CR = 100,000 / 6,267 = 15.96x
```

---

## 6. MUTATION RATE ESTIMATION

### 6.1 Strided Sampling Mutation Rate

**Code Reference:** `app/services/adaptive_engine.py` lines 25-33

```python
def evaluate_mutation_rate(cls, original: bytes, reference: bytes) -> float:
    sample_len = min(len(original), len(reference), 2048)
    sample_orig = original[:sample_len:4]  # Every 4th byte
    sample_ref = reference[:sample_len:4]
    diffs = sum(1 for a, b in zip(sample_orig, sample_ref) if a != b)
    return diffs / max(1, len(sample_orig))
```

**Formula:**
```
μ = (Number of differing bytes in sample) / (Sample size)

where:
  Sample strategy: Every 4th byte of first 2048 bytes
  Sample size = min(2048, |C|, |R|) / 4
```

**Example:**
```
|C| = 100,000 bytes
|R| = 100,000 bytes
Sample: First 2048 bytes, every 4th → 512 samples

If 25 out of 512 samples differ:
  μ = 25 / 512 = 0.049 (4.9% mutation)
```

**Use Case:** Determines suitability of delta encoding
- μ < 20% → Delta encoding highly effective
- μ > 80% → Delta encoding counterproductive

---

## 7. ADAPTIVE SELECTION OBJECTIVE

### 7.1 Implicit Optimization Objective

**Code Reference:** `app/services/adaptive_engine.py` decision logic (lines 55-104)

**Implicit Objective:**
```
minimize: T_total = T_decision + T_encoding + T_transfer + T_decoding

subject to:
  - If is_lossy: MSE ≤ ε_max (ε_max = 0.6)
  - If lossless: SHA-256(C') = SHA-256(C)
  - T_total < T_baseline (must achieve savings)
  - Predicted_savings ≥ 15% (safety margin)
```

**Safety Margin (Code Reference: line 20):**
```python
SAFETY_MARGIN_PCT = 15.0
```

**Rationale:** Avoid marginal compression where small variations could cause anti-compression.

---

### 7.2 Decision Criteria (Heuristic Rules)

**Code Reference:** `adaptive_engine.py` lines 55-104

**Rule-Based Decision Tree:**
```
IF BW > 100 Mbps:
    SELECT baseline
    REASON: T_encoding > T_transfer_savings

ELSE IF BW < 5 Mbps AND is_vector AND μ < 20%:
    SELECT delta_zstandard
    REASON: Extreme compression (15-30x) yields massive savings

ELSE IF BW < 5 Mbps AND is_vector:
    SELECT quant_zstandard
    REASON: Lossy quantization acceptable for numerical data

ELSE IF 5 Mbps ≤ BW ≤ 20 Mbps AND μ < 20%:
    SELECT delta_lz4
    REASON: Fast compression with moderate savings

ELSE IF 5 Mbps ≤ BW ≤ 20 Mbps:
    SELECT lz4
    REASON: Sub-millisecond encoding

ELSE:
    SELECT zstandard
    REASON: General-purpose compression

where:
  BW = bandwidth (Mbps)
  is_vector = payload is float32 numerical array
  μ = mutation rate (0.0 to 1.0)
```

---

## 8. LOSSLESS VERIFICATION

### 8.1 SHA-256 Hash Comparison

**Code Reference:** `app/services/adaptive_engine.py` line 179

```python
verified = (hashlib.sha256(reconstructed).hexdigest() == 
            hashlib.sha256(original_data).hexdigest())
```

**Formula:**
```
Lossless_verified = (H(C') = H(C))

where:
  H(·) = SHA-256 hash function
  C    = original data
  C'   = reconstructed data
```

**Guarantee:** If H(C') = H(C), then C' = C with probability 1 - 2^(-256) ≈ 1 (hash collision negligible)

---

### 8.2 Lossy Verification (MSE Threshold)

**Code Reference:** `app/services/adaptive_engine.py` line 181

```python
verified = (mse < 0.6)
```

**Formula:**
```
Lossy_verified = (MSE < ε_max)

where:
  ε_max = 0.6 (empirical threshold)
```

**Note:** Threshold is application-specific. For game state:
- Critical data (player health, position): MSE < 0.01
- Non-critical data (cosmetic effects): MSE < 1.0

---

## 9. NETWORK PROFILE DEFINITIONS

**Code Reference:** `app/config.py` lines 46-82

| Profile | Bandwidth (Mbps) | Latency (ms) | Packet Loss (%) | Description |
|---------|------------------|--------------|-----------------|-------------|
| **unrestricted** | 0 (∞) | 0 | 0.0 | Local I/O (~3200 Mbps) |
| **high** | 20.0 | 10 | 0.0 | Fast Wi-Fi / LTE |
| **medium** | 10.0 | 25 | 0.0 | Standard Wi-Fi |
| **low** | 5.0 | 50 | 1.0 | Degraded 3G / Congested Wi-Fi |
| **very_low** | 1.0 | 120 | 3.0 | Edge connection |

**Formula Integration:**
```
T_transfer(S, profile) = (S × 8) / (profile.bandwidth × 1000) + profile.latency
```

---

## 10. SUMMARY OF ALL FORMULAS (Quick Reference)

| Formula | Symbol | Units | Source File | Line |
|---------|--------|-------|-------------|------|
| Compression Ratio | CR = S_original / S_encoded | dimensionless | adaptive_engine.py | 147 |
| Data Reduction | Reduction% = (1 - 1/CR) × 100 | percent | — | calculated |
| Total Time | T_total = T_decision + T_encoding + T_transfer + T_decoding | ms | adaptive_engine.py | 184 |
| Time Saved | T_saved = T_baseline - T_total | ms | adaptive_engine.py | 185 |
| Saving % | Saving% = (T_saved / T_baseline) × 100 | percent | adaptive_engine.py | 186 |
| Transfer Time | T_transfer = (S × 8) / (BW × 1000) + L | ms | benchmark_engine.py | 73-80 |
| MSE | MSE = (1/n) Σ(x_i - x̂_i)² | dimensionless | turboquant.py | 77 |
| Delta Encoding | Δ[i] = C[i] ⊕ R[i] | bytes | delta.py | 29-30 |
| Delta Reconstruction | C[i] = Δ[i] ⊕ R[i] | bytes | delta.py | 46-48 |
| Quantization | q_i = clip(round((x_i - x_min) / Δ), 0, L-1) | integer | turboquant.py | 51 |
| Dequantization | x̂_i = x_min + q_i · Δ | float32 | turboquant.py | 108 |
| Mutation Rate | μ = diffs / sample_size | 0.0-1.0 | adaptive_engine.py | 32 |

---

**END OF MATHEMATICAL FORMULATIONS**

**Next Steps:**
1. Use these formulas in paper Methodology section
2. Cite source files in paper (e.g., "as implemented in adaptive_engine.py line 147")
3. Verify formulas against generated experimental data
4. Add derivations if required by reviewers

---
