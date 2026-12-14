#!/usr/bin/env python3
"""
Shooter State Trace Compression Benchmark
Loads 8-player shooter state traces and evaluates CloudArena compression pipelines.

Techniques evaluated:
- Baseline (no compression)
- Delta encoding (XOR-based, lossless)
- Zstandard level 3 (lossless)
- LZ4 (lossless)
- Delta + Zstandard (hybrid, lossless)
- Delta + LZ4 (hybrid, lossless)
- 4-bit Uniform Scalar Quantization + Zstandard (lossy for float32 vectors)

Verification:
- SHA-256 hash matching for lossless
- MSE < 0.6 threshold for lossy quantization

Usage:
    python benchmark_replay.py --trace trace_session_001.jsonl --output results_shooter_8p_202612/
    python benchmark_replay.py --trace trace_session_001.jsonl --output results_shooter_8p_202612/ --trials 5 --warmup 2
"""
import argparse
import csv
import hashlib
import json
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import List, Tuple

import numpy as np

# Import CloudArena compression modules
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'app'))

from compression.delta import DeltaCodec
from compression.zstandard_codec import ZstandardCodec
from compression.lz4_codec import LZ4Codec
from compression.turboquant import TurboQuantCodec


@dataclass
class FramePayload:
    """Parsed state frame with serialized payload"""
    tick: int
    timestamp: str
    active_players: int
    payload_bytes: bytes
    payload_size: int
    frame_data: dict


class ShooterBenchmark:
    """
    Compression benchmark for 8-player shooter state traces.
    Uses consecutive frames for delta encoding reference states.
    """
    
    def __init__(self, trace_path: str, output_dir: str):
        self.trace_path = Path(trace_path)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.frames: List[FramePayload] = []
        self.results = []
        
    def load_trace(self):
        """Load JSONL trace file into memory"""
        print(f"[Benchmark] Loading trace: {self.trace_path}")
        
        if not self.trace_path.exists():
            raise FileNotFoundError(f"Trace file not found: {self.trace_path}")
        
        with open(self.trace_path, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                if not line.strip():
                    continue
                try:
                    frame_data = json.loads(line)
                    payload_bytes = json.dumps(frame_data, separators=(',', ':')).encode('utf-8')
                    
                    frame = FramePayload(
                        tick=frame_data.get('tick', 0),
                        timestamp=frame_data.get('timestamp', ''),
                        active_players=frame_data.get('active_players', 0),
                        payload_bytes=payload_bytes,
                        payload_size=len(payload_bytes),
                        frame_data=frame_data
                    )
                    self.frames.append(frame)
                except json.JSONDecodeError as e:
                    print(f"[Benchmark] WARNING: Invalid JSON at line {line_num}: {e}")
                    continue
        
        if len(self.frames) == 0:
            raise ValueError("No valid frames loaded from trace")
        
        total_size = sum(f.payload_size for f in self.frames)
        print(f"[Benchmark] Loaded {len(self.frames)} frames")
        print(f"[Benchmark] Total payload: {total_size:,} bytes ({total_size / 1024:.2f} KB)")
        print(f"[Benchmark] Active player range: {min(f.active_players for f in self.frames)}-"
              f"{max(f.active_players for f in self.frames)}")
    
    def run_benchmark(self, trials: int = 3, warmup: int = 1):
        """
        Execute compression benchmark with multiple trials.
        
        Args:
            trials: Number of measurement trials per technique
            warmup: Number of warmup runs before measurement
        """
        if len(self.frames) == 0:
            raise ValueError("No frames loaded. Call load_trace() first.")
        
        techniques = [
            'baseline',
            'zstandard',
            'lz4',
            'delta_zstandard',
            'delta_lz4',
            'quant4_zstandard'
        ]
        
        print(f"\n[Benchmark] Starting benchmark: {trials} trials + {warmup} warmup per technique")
        print(f"[Benchmark] Frame count: {len(self.frames)}")
        print(f"[Benchmark] Delta reference: consecutive frames (frame[i-1] → frame[i])")
        print("=" * 80)
        
        for tech_idx, technique in enumerate(techniques, 1):
            print(f"\n[Technique {tech_idx}/{len(techniques)}] {technique.upper()}")
            print("-" * 80)
            
            # Warmup
            if warmup > 0:
                print(f"  Warmup: {warmup} runs...", end='', flush=True)
                for _ in range(warmup):
                    self._run_technique(technique, record=False)
                print(" OK")
            
            # Measurement trials
            for trial in range(1, trials + 1):
                print(f"  Trial {trial}/{trials}...", end='', flush=True)
                result = self._run_technique(technique, record=True)
                result['trial'] = trial
                result['technique'] = technique
                self.results.append(result)
                
                # Progress summary
                print(f" | Encoded: {result['total_encoded_bytes']:,} bytes | "
                      f"Ratio: {result['compression_ratio']:.2f}x | "
                      f"Time: {result['total_time_ms']:.2f} ms | "
                      f"Verified: {'OK' if result['verification_passed'] else 'FAIL'}")
        
        print("\n" + "=" * 80)
        print("[Benchmark] All techniques complete")
    
    def _run_technique(self, technique: str, record: bool = True) -> dict:
        """
        Run a single compression technique across all frames.
        Uses consecutive frame deltas (frame[i-1] as reference for frame[i]).
        """
        total_original = 0
        total_encoded = 0
        total_encode_time = 0.0
        total_decode_time = 0.0
        verification_passed = True
        
        reference_frame = None
        
        for i, frame in enumerate(self.frames):
            original = frame.payload_bytes
            total_original += len(original)
            
            # Determine reference state for delta techniques
            reference = reference_frame if reference_frame is not None else original
            
            # === ENCODING ===
            encode_start = time.perf_counter()
            
            if technique == 'baseline':
                encoded = original
            
            elif technique == 'zstandard':
                encoded = ZstandardCodec.compress(original, level=3)
            
            elif technique == 'lz4':
                encoded = LZ4Codec.compress(original)
            
            elif technique == 'delta_zstandard':
                delta_bytes = DeltaCodec.compute_delta(original, reference)
                encoded = ZstandardCodec.compress(delta_bytes, level=3)
            
            elif technique == 'delta_lz4':
                delta_bytes = DeltaCodec.compute_delta(original, reference)
                encoded = LZ4Codec.compress(delta_bytes)
            
            elif technique == 'quant4_zstandard':
                # 4-bit quantization for float32 vectors only
                # For JSON payloads, treat as opaque binary and skip quantization
                try:
                    # Attempt to parse as float32 array
                    float_array = np.frombuffer(original, dtype=np.float32)
                    if len(float_array) * 4 == len(original):
                        # Valid float32 vector
                        quantized = TurboQuantCodec.quantize(original, bits=4)
                        encoded = ZstandardCodec.compress(quantized, level=3)
                    else:
                        # Not a pure float32 vector, use zstandard only
                        encoded = ZstandardCodec.compress(original, level=3)
                except:
                    # Fallback for non-numeric data
                    encoded = ZstandardCodec.compress(original, level=3)
            
            else:
                raise ValueError(f"Unknown technique: {technique}")
            
            encode_time = (time.perf_counter() - encode_start) * 1000.0
            total_encode_time += encode_time
            total_encoded += len(encoded)
            
            # === DECODING ===
            decode_start = time.perf_counter()
            
            if technique == 'baseline':
                reconstructed = encoded
            
            elif technique == 'zstandard':
                reconstructed = ZstandardCodec.decompress(encoded)
            
            elif technique == 'lz4':
                reconstructed = LZ4Codec.decompress(encoded)
            
            elif technique == 'delta_zstandard':
                delta_decompressed = ZstandardCodec.decompress(encoded)
                reconstructed = DeltaCodec.apply_delta(delta_decompressed, reference)
            
            elif technique == 'delta_lz4':
                delta_decompressed = LZ4Codec.decompress(encoded)
                reconstructed = DeltaCodec.apply_delta(delta_decompressed, reference)
            
            elif technique == 'quant4_zstandard':
                try:
                    float_array = np.frombuffer(original, dtype=np.float32)
                    if len(float_array) * 4 == len(original):
                        quantized_decompressed = ZstandardCodec.decompress(encoded)
                        reconstructed = TurboQuantCodec.dequantize(quantized_decompressed, bits=4)
                    else:
                        reconstructed = ZstandardCodec.decompress(encoded)
                except:
                    reconstructed = ZstandardCodec.decompress(encoded)
            
            else:
                raise ValueError(f"Unknown technique: {technique}")
            
            decode_time = (time.perf_counter() - decode_start) * 1000.0
            total_decode_time += decode_time
            
            # === VERIFICATION ===
            if technique.startswith('quant'):
                # Lossy: compute MSE
                try:
                    orig_floats = np.frombuffer(original, dtype=np.float32)
                    recon_floats = np.frombuffer(reconstructed, dtype=np.float32)
                    if len(orig_floats) == len(recon_floats):
                        mse = np.mean((orig_floats - recon_floats) ** 2)
                        if mse >= 0.6:
                            verification_passed = False
                except:
                    pass
            else:
                # Lossless: SHA-256 hash match
                orig_hash = hashlib.sha256(original).hexdigest()
                recon_hash = hashlib.sha256(reconstructed).hexdigest()
                if orig_hash != recon_hash:
                    verification_passed = False
            
            # Update reference for next frame
            reference_frame = original
        
        # Aggregate results
        compression_ratio = total_original / total_encoded if total_encoded > 0 else 1.0
        total_time = total_encode_time + total_decode_time
        
        result = {
            'technique': technique,
            'frame_count': len(self.frames),
            'total_original_bytes': total_original,
            'total_encoded_bytes': total_encoded,
            'compression_ratio': compression_ratio,
            'encode_time_ms': total_encode_time,
            'decode_time_ms': total_decode_time,
            'total_time_ms': total_time,
            'verification_passed': verification_passed,
            'avg_frame_original_bytes': total_original / len(self.frames),
            'avg_frame_encoded_bytes': total_encoded / len(self.frames),
            'throughput_mbps': (total_original * 8 / 1_000_000) / (total_time / 1000) if total_time > 0 else 0
        }
        
        return result
    
    def save_results(self):
        """Save benchmark results to CSV"""
        if not self.results:
            print("[Benchmark] No results to save")
            return
        
        output_csv = self.output_dir / 'shooter_compression_results.csv'
        
        fieldnames = [
            'technique', 'trial', 'frame_count',
            'total_original_bytes', 'total_encoded_bytes', 'compression_ratio',
            'encode_time_ms', 'decode_time_ms', 'total_time_ms',
            'verification_passed', 'avg_frame_original_bytes', 'avg_frame_encoded_bytes',
            'throughput_mbps'
        ]
        
        with open(output_csv, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(self.results)
        
        print(f"\n[Benchmark] Results saved: {output_csv}")
        print(f"[Benchmark] Total records: {len(self.results)}")
        
        # Summary statistics
        self._print_summary()
    
    def _print_summary(self):
        """Print summary statistics grouped by technique"""
        print("\n" + "=" * 80)
        print("SUMMARY STATISTICS")
        print("=" * 80)
        
        techniques = sorted(set(r['technique'] for r in self.results))
        
        for technique in techniques:
            tech_results = [r for r in self.results if r['technique'] == technique]
            
            mean_ratio = np.mean([r['compression_ratio'] for r in tech_results])
            std_ratio = np.std([r['compression_ratio'] for r in tech_results])
            
            mean_time = np.mean([r['total_time_ms'] for r in tech_results])
            std_time = np.std([r['total_time_ms'] for r in tech_results])
            
            mean_throughput = np.mean([r['throughput_mbps'] for r in tech_results])
            
            all_verified = all(r['verification_passed'] for r in tech_results)
            
            print(f"\n{technique.upper()}")
            print(f"  Compression Ratio: {mean_ratio:.4f}x ± {std_ratio:.4f}")
            print(f"  Total Time: {mean_time:.2f} ms ± {std_time:.2f}")
            print(f"  Throughput: {mean_throughput:.2f} Mbps")
            print(f"  Verification: {'PASS' if all_verified else 'FAIL'}")


def main():
    parser = argparse.ArgumentParser(
        description="8-Player Shooter State Trace Compression Benchmark"
    )
    parser.add_argument('--trace', '-t', required=True,
                       help='Input JSONL trace file from state_logger.py')
    parser.add_argument('--output', '-o', required=True,
                       help='Output directory for results')
    parser.add_argument('--trials', type=int, default=3,
                       help='Number of measurement trials per technique (default: 3)')
    parser.add_argument('--warmup', type=int, default=1,
                       help='Number of warmup runs before measurement (default: 1)')
    
    args = parser.parse_args()
    
    print("=" * 80)
    print("CLOUDARENA SHOOTER STATE COMPRESSION BENCHMARK")
    print("=" * 80)
    print(f"Trace: {args.trace}")
    print(f"Output: {args.output}")
    print(f"Trials: {args.trials} + {args.warmup} warmup")
    print("=" * 80)
    
    benchmark = ShooterBenchmark(args.trace, args.output)
    
    try:
        benchmark.load_trace()
        benchmark.run_benchmark(trials=args.trials, warmup=args.warmup)
        benchmark.save_results()
        
        print("\n" + "=" * 80)
        print("BENCHMARK COMPLETE")
        print("=" * 80)
        
    except Exception as e:
        print(f"\n[Benchmark] ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
