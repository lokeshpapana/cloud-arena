import os
import sys
import hashlib
import numpy as np
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from app.database.database import init_db
from app.compression.zstandard_codec import ZstandardCodec
from app.compression.lz4_codec import LZ4Codec
from app.compression.zip_codec import ZipCodec
from app.compression.delta import DeltaCodec
from app.compression.turboquant import TurboQuantCodec
from app.services.compression_laboratory import CompressionLaboratory
from app.services.adaptive_engine import AdaptiveEngine
from app.services.benchmark_engine import BenchmarkEngine

def sha256_of(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def test_stage5_and_6():
    print("=== STARTING STAGE 5 & 6 ACCEPTANCE TESTS (COMPRESSION LAB & ADAPTIVE ENGINE) ===")
    init_db()

    # 1. TEST: Individual Lossless Codecs Exact Reconstruction
    print("\n--- Test 1: Codec Verification (Lossless Exact Match) ---")
    raw_sample = b"CloudArena tank physics game state data sample with repeated sequences! " * 200
    orig_hash = sha256_of(raw_sample)

    # Zstandard
    z_enc = ZstandardCodec.compress(raw_sample)
    z_dec = ZstandardCodec.decompress(z_enc)
    assert sha256_of(z_dec) == orig_hash, "Zstandard reconstruction hash mismatch"
    print(f"  [OK] Zstandard: {len(raw_sample)}B -> {len(z_enc)}B (Ratio: {len(raw_sample)/len(z_enc):.2f}x) - Exact Hash Match")

    # LZ4
    lz_enc = LZ4Codec.compress(raw_sample)
    lz_dec = LZ4Codec.decompress(lz_enc)
    assert sha256_of(lz_dec) == orig_hash, "LZ4 reconstruction hash mismatch"
    print(f"  [OK] LZ4: {len(raw_sample)}B -> {len(lz_enc)}B (Ratio: {len(raw_sample)/len(lz_enc):.2f}x) - Exact Hash Match")

    # ZIP
    zip_enc = ZipCodec.compress(raw_sample)
    zip_dec = ZipCodec.decompress(zip_enc)
    assert sha256_of(zip_dec) == orig_hash, "ZIP reconstruction hash mismatch"
    print(f"  [OK] ZIP: {len(raw_sample)}B -> {len(zip_enc)}B (Ratio: {len(raw_sample)/len(zip_enc):.2f}x) - Exact Hash Match")

    # 2. TEST: Delta Encoding Exact Reconstruction
    print("\n--- Test 2: Delta Encoding Exact Reconstruction ---")
    ref_sample = bytearray(raw_sample)
    # Mutate 5% of bytes
    for i in range(0, len(ref_sample), 20):
        ref_sample[i] = (ref_sample[i] + 7) % 256
    ref_bytes = bytes(ref_sample)

    delta_payload = DeltaCodec.compute_delta(raw_sample, ref_bytes)
    reconstructed_from_delta = DeltaCodec.apply_delta(delta_payload, ref_bytes)
    assert sha256_of(reconstructed_from_delta) == orig_hash, "Delta reconstruction hash mismatch"
    print(f"  [OK] Delta Encoding: Reconstructed exact SHA-256 match bit-for-bit!")

    # 3. TEST: TurboQuant Vector Quantization (4-bit & 2-bit)
    print("\n--- Test 3: TurboQuant Vector Quantization (Lossy with MSE Tracking) ---")
    floats = np.random.randn(1000).astype(np.float32)
    float_bytes = floats.tobytes()

    # 4-bit
    tq4_enc, mse4, n4 = TurboQuantCodec.quantize(float_bytes, bits=4)
    tq4_dec = TurboQuantCodec.dequantize(tq4_enc)
    assert len(tq4_dec) == len(float_bytes), "TurboQuant 4-bit output size mismatch"
    print(f"  [OK] TurboQuant 4-Bit: {len(float_bytes)}B -> {len(tq4_enc)}B (Ratio: {len(float_bytes)/len(tq4_enc):.2f}x) | MSE: {mse4:.5f}")
    assert mse4 < 0.05, f"4-bit MSE unexpectedly high: {mse4}"

    # 2-bit
    tq2_enc, mse2, n2 = TurboQuantCodec.quantize(float_bytes, bits=2)
    tq2_dec = TurboQuantCodec.dequantize(tq2_enc)
    assert len(tq2_dec) == len(float_bytes), "TurboQuant 2-bit output size mismatch"
    print(f"  [OK] TurboQuant 2-Bit: {len(float_bytes)}B -> {len(tq2_enc)}B (Ratio: {len(float_bytes)/len(tq2_enc):.2f}x) | MSE: {mse2:.5f}")
    assert mse2 < 0.6, f"2-bit MSE unexpectedly high: {mse2}"

    # Verification: Non-vector data MUST be rejected by TurboQuant
    try:
        TurboQuantCodec.quantize(b"not a float array! (odd length)")
        assert False, "TurboQuant should have rejected incompatible non-vector data"
    except ValueError as e:
        print(f"  [OK] Properly rejected non-vector data: {e}")

    # 4. TEST: Full Controlled Suite Execution via CompressionLaboratory
    print("\n--- Test 4: Full Controlled Suite Execution (All Techniques) ---")
    suite_result = CompressionLaboratory.execute_suite(
        input_key="vector_state_100k",
        network_profile="low",
        requested_technique="all"
    )
    assert suite_result["status"] == "success"
    runs = suite_result["runs"]
    print(f"  [OK] Executed suite of {len(runs)} techniques under identical input and 'low' (5 Mbps) profile:")
    print("  " + "-" * 88)
    print("  | Technique             | Encoded (B) | Ratio | Dec (ms) | Enc (ms) | Total (ms) | Saved % | Lossy |")
    print("  " + "-" * 88)
    for r in runs:
        print(f"  | {r['technique']:21s} | {r['encoded_size']:11d} | {r['compression_ratio']:5.2f} | {r['decision_time_ms']:8.2f} | {r['encoding_time_ms']:8.2f} | {r['total_time_ms']:10.2f} | {r['saving_percentage']:6.1f}% | {str(r['is_lossy']):5s} |")
    print("  " + "-" * 88)

    # 5. TEST: Adaptive Engine Overhead and Selection Rationales
    print("\n--- Test 5: Adaptive Engine Decision Overhead & Intelligence ---")
    
    # Case A: Low Bandwidth (5 Mbps) -> Should pick compression to save time
    adapt_low = CompressionLaboratory.execute_technique(
        technique="adaptive",
        original_data=float_bytes,
        input_desc="Float Vectors (Low BW)",
        is_vector=True,
        network_profile="low",
        baseline_time_ms=suite_result["baseline_time_ms"]
    )
    print(f"  [OK] Low Bandwidth Adaptation: {adapt_low['technique']} | Total: {adapt_low['total_time_ms']} ms | Saved: {adapt_low['saving_percentage']:.1f}%")
    print(f"       Rationale: {adapt_low['notes']}")
    assert adapt_low["decision_time_ms"] >= 0.0, "Decision time must be recorded"
    assert adapt_low["saving_percentage"] > 0, "Adaptive engine should achieve positive time savings in low bandwidth"

    # Case B: Unrestricted Bandwidth (Local 3200 Mbps) -> Should pick baseline
    adapt_fast = CompressionLaboratory.execute_technique(
        technique="adaptive",
        original_data=float_bytes,
        input_desc="Float Vectors (Fast BW)",
        is_vector=True,
        network_profile="unrestricted",
        baseline_time_ms=0.5
    )
    print(f"  [OK] High Bandwidth Adaptation: {adapt_fast['technique']} | Total: {adapt_fast['total_time_ms']} ms")
    print(f"       Rationale: {adapt_fast['notes']}")
    assert "baseline" in adapt_fast["technique"], "Should select baseline when compression overhead exceeds transfer savings"

    print("\n=== ALL STAGE 5 & 6 ACCEPTANCE TESTS PASSED SUCCESSFULLY! ===")

if __name__ == "__main__":
    test_stage5_and_6()
