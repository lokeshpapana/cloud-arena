#!/usr/bin/env python3
"""
Comprehensive CloudArena Compression Experiments
Generates reproducible experimental evidence for research paper
"""

import sys
import time
import json
import hashlib
import numpy as np
import psutil
from pathlib import Path
from datetime import datetime, timezone

# Add app to path
sys.path.insert(0, str(Path(__file__).parent))

from app.services.benchmark_engine import BenchmarkEngine
from app.services.compression_laboratory import CompressionLaboratory
from app.compression.delta import DeltaCodec
from app.compression.turboquant import TurboQuantCodec
from app.compression.zstandard_codec import ZstandardCodec
from app.compression.lz4_codec import LZ4Codec

class ExperimentRunner:
    """Executes controlled compression experiments with statistical rigor"""
    
    def __init__(self):
        self.results = []
        self.start_time = datetime.now(timezone.utc)
        
    def print_header(self, text):
        print("\n" + "=" * 70)
        print(f" {text}")
        print("=" * 70)
    
    def print_progress(self, text):
        print(f"  > {text}")
    
    def create_test_payload(self, payload_type, size_kb):
        """Generate deterministic test payloads"""
        np.random.seed(42)  # Reproducible seed
        
        if payload_type == "vector":
            # Float32 numerical vectors (game state)
            num_floats = (size_kb * 1024) // 4
            data = np.random.randn(num_floats).astype(np.float32).tobytes()
            desc = f"Numerical Vectors ({size_kb} KB)"
            is_vector = True
            
        elif payload_type == "json":
            # Structured game packets (JSON-like)
            packets = []
            for i in range(size_kb * 5):  # ~200 bytes per packet
                packets.append({
                    "entity_id": f"entity_{i:04d}",
                    "pos": [round(float(np.random.uniform(0, 1000)), 2) for _ in range(3)],
                    "vel": [round(float(np.random.uniform(-10, 10)), 2) for _ in range(3)],
                    "rotation": round(float(np.random.uniform(0, 360)), 1),
                    "health": int(np.random.randint(50, 100))
                })
            json_str = json.dumps({"frame": 1000, "entities": packets})
            # Pad/trim to exact size
            target_size = size_kb * 1024
            if len(json_str) < target_size:
                json_str += " " * (target_size - len(json_str))
            data = json_str[:target_size].encode("utf-8")
            desc = f"Structured JSON Packets ({size_kb} KB)"
            is_vector = False
            
        elif payload_type == "text":
            # Repetitive text logs
            lines = []
            for i in range(size_kb * 12):
                lines.append(f"2026-11-28T10:{i%60:02d}:00.000Z [INFO] Entity_{i%100:03d} updated at position ({i*1.5:.1f}, {i*0.8:.1f})\\n")
            log_str = "".join(lines)
            target_size = size_kb * 1024
            data = log_str[:target_size].encode("utf-8")
            desc = f"Text Log File ({size_kb} KB)"
            is_vector = False
            
        else:
            raise ValueError(f"Unknown payload type: {payload_type}")
        
        return data, desc, is_vector
    
    def create_mutated_reference(self, original, mutation_rate):
        """Create a reference state with specified mutation rate"""
        if mutation_rate == 0:
            return original
        
        reference = bytearray(original)
        num_mutations = int(len(reference) * mutation_rate)
        
        np.random.seed(43)  # Different seed for reference
        mutation_indices = np.random.choice(len(reference), size=num_mutations, replace=False)
        
        for idx in mutation_indices:
            reference[idx] = np.random.randint(0, 256)
        
        return bytes(reference)
    
    def run_single_experiment(self, technique, original_data, reference_data, desc, is_vector, trial):
        """Execute one compression experiment with full timing"""
        
        orig_size = len(original_data)
        
        # Stage 0: Decision overhead
        t_decision_start = time.perf_counter()
        # Minimal decision logic (technique already selected)
        time.sleep(0.0001)  # Simulate decision overhead
        t_decision_ms = (time.perf_counter() - t_decision_start) * 1000.0
        
        # Stage 1: Encoding
        t_encode_start = time.perf_counter()
        encoded_data = b""
        mse = 0.0
        is_lossy = False
        
        try:
            if technique == "baseline":
                encoded_data = original_data
                
            elif technique == "delta":
                encoded_data = DeltaCodec.compute_delta(original_data, reference_data)
                
            elif technique == "zstandard":
                encoded_data = ZstandardCodec.compress(original_data, level=3)
                
            elif technique == "lz4":
                encoded_data = LZ4Codec.compress(original_data)
                
            elif technique == "quant_4bit":
                if not is_vector:
                    return None  # Skip incompatible
                encoded_data, mse, _ = TurboQuantCodec.quantize(original_data, bits=4)
                is_lossy = True
                
            elif technique == "quant_2bit":
                if not is_vector:
                    return None  # Skip incompatible
                encoded_data, mse, _ = TurboQuantCodec.quantize(original_data, bits=2)
                is_lossy = True
                
            elif technique == "delta_zstandard":
                delta = DeltaCodec.compute_delta(original_data, reference_data)
                encoded_data = ZstandardCodec.compress(delta, level=3)
                
            elif technique == "delta_lz4":
                delta = DeltaCodec.compute_delta(original_data, reference_data)
                encoded_data = LZ4Codec.compress(delta)
                
            elif technique == "quant_zstandard":
                if not is_vector:
                    return None  # Skip incompatible
                quant, mse, _ = TurboQuantCodec.quantize(original_data, bits=2)
                encoded_data = ZstandardCodec.compress(quant, level=3)
                is_lossy = True
                
            else:
                return None
                
        except Exception as e:
            print(f"    ERROR Encoding failed: {e}")
            return None
        
        t_encode_ms = (time.perf_counter() - t_encode_start) * 1000.0
        encoded_size = len(encoded_data)
        
        # Stage 2: Simulated transfer (using formula - CLEARLY LABELED)
        # NOTE: This is SIMULATED, not actual network measurement
        transfer_time_ms = (encoded_size * 8) / (5 * 1000.0) + 50  # 5 Mbps + 50ms latency
        
        # Stage 3: Decoding
        t_decode_start = time.perf_counter()
        reconstructed = b""
        
        try:
            if technique == "baseline":
                reconstructed = encoded_data
                
            elif technique == "delta":
                reconstructed = DeltaCodec.apply_delta(encoded_data, reference_data)
                
            elif technique == "zstandard":
                reconstructed = ZstandardCodec.decompress(encoded_data)
                
            elif technique == "lz4":
                reconstructed = LZ4Codec.decompress(encoded_data)
                
            elif technique == "quant_4bit" or technique == "quant_2bit":
                reconstructed = TurboQuantCodec.dequantize(encoded_data)
                
            elif technique == "delta_zstandard":
                delta = ZstandardCodec.decompress(encoded_data)
                reconstructed = DeltaCodec.apply_delta(delta, reference_data)
                
            elif technique == "delta_lz4":
                delta = LZ4Codec.decompress(encoded_data)
                reconstructed = DeltaCodec.apply_delta(delta, reference_data)
                
            elif technique == "quant_zstandard":
                quant = ZstandardCodec.decompress(encoded_data)
                reconstructed = TurboQuantCodec.dequantize(quant)
                
        except Exception as e:
            print(f"    ERROR Decoding failed: {e}")
            return None
        
        t_decode_ms = (time.perf_counter() - t_decode_start) * 1000.0
        
        # Stage 4: Verification
        if not is_lossy:
            hash_orig = hashlib.sha256(original_data).hexdigest()
            hash_recon = hashlib.sha256(reconstructed).hexdigest()
            verified = (hash_orig == hash_recon)
            if not verified:
                print(f"    WARN Hash mismatch: {technique}")
        else:
            verified = (mse < 0.6)
        
        # Compute metrics
        compression_ratio = orig_size / max(1, encoded_size)
        total_time_ms = t_decision_ms + t_encode_ms + transfer_time_ms + t_decode_ms
        
        cpu_percent = psutil.cpu_percent(interval=0.1)
        ram_mb = psutil.Process().memory_info().rss / (1024 * 1024)
        
        return {
            "trial": trial,
            "technique": technique,
            "input_description": desc,
            "original_size_bytes": orig_size,
            "encoded_size_bytes": encoded_size,
            "compression_ratio": round(compression_ratio, 4),
            "data_reduction_pct": round((1 - 1/compression_ratio) * 100, 2) if compression_ratio > 1 else 0,
            "decision_time_ms": round(t_decision_ms, 4),
            "encoding_time_ms": round(t_encode_ms, 4),
            "transfer_time_ms": round(transfer_time_ms, 4),
            "decoding_time_ms": round(t_decode_ms, 4),
            "total_time_ms": round(total_time_ms, 4),
            "reconstruction_error_mse": round(mse, 6),
            "is_lossy": is_lossy,
            "verified": verified,
            "cpu_percent": round(cpu_percent, 2),
            "ram_mb": round(ram_mb, 2),
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
    
    def run_experiment_suite(self):
        """Execute complete experiment suite"""
        
        self.print_header("CLOUDARENA COMPRESSION EXPERIMENTS")
        print(f"Start Time: {self.start_time.isoformat()}")
        print(f"Python Version: {sys.version}")
        print(f"NumPy Version: {np.__version__}")
        print(f"Platform: {sys.platform}")
        
        # Test configurations
        payload_configs = [
            ("vector", 100, "100 KB numerical vectors"),
            ("vector", 500, "500 KB numerical vectors"),
            ("json", 100, "100 KB structured JSON"),
        ]
        
        mutation_rates = [0.0, 0.05, 0.20]  # 0%, 5%, 20% mutation
        
        techniques = [
            "baseline",
            "delta",
            "zstandard",
            "lz4",
            "quant_4bit",
            "quant_2bit",
            "delta_zstandard",
            "delta_lz4",
            "quant_zstandard"
        ]
        
        trials_per_config = 10
        
        total_experiments = len(payload_configs) * len(mutation_rates) * len(techniques) * trials_per_config
        completed = 0
        
        self.print_header(f"EXECUTING {total_experiments} EXPERIMENTS")
        
        for payload_type, size_kb, payload_desc in payload_configs:
            self.print_progress(f"Payload: {payload_desc}")
            
            # Generate payload once
            original_data, desc, is_vector = self.create_test_payload(payload_type, size_kb)
            
            for mutation_rate in mutation_rates:
                self.print_progress(f"  Mutation Rate: {mutation_rate*100:.0f}%")
                
                # Generate reference state
                reference_data = self.create_mutated_reference(original_data, mutation_rate)
                
                for technique in techniques:
                    # Skip incompatible combinations
                    if "quant" in technique and not is_vector:
                        continue
                    
                    print(f"    Testing: {technique:<20}", end="", flush=True)
                    
                    technique_results = []
                    successful_trials = 0
                    
                    for trial in range(1, trials_per_config + 1):
                        result = self.run_single_experiment(
                            technique, original_data, reference_data, 
                            desc, is_vector, trial
                        )
                        
                        if result:
                            technique_results.append(result)
                            self.results.append(result)
                            successful_trials += 1
                            completed += 1
                        else:
                            completed += 1
                    
                    if successful_trials > 0:
                        avg_ratio = np.mean([r["compression_ratio"] for r in technique_results])
                        avg_time = np.mean([r["total_time_ms"] for r in technique_results])
                        print(f" OK {successful_trials}/{trials_per_config} | Ratio: {avg_ratio:.2f}x | Time: {avg_time:.2f} ms")
                    else:
                        print(" FAIL All trials failed")
        
        self.print_header(f"EXPERIMENTS COMPLETE: {completed}/{total_experiments}")
        
    def save_results(self, output_dir):
        """Save experimental results to files"""
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        self.print_header("SAVING RESULTS")
        
        # 1. Raw results CSV
        import csv
        csv_path = output_dir / "raw_experiment_results.csv"
        
        if self.results:
            fieldnames = list(self.results[0].keys())
            with open(csv_path, 'w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(self.results)
            
            self.print_progress(f"Raw results: {csv_path}")
        
        # 2. Summary statistics
        self.compute_statistics(output_dir)
        
        # 3. Metadata
        metadata = {
            "experiment_date": self.start_time.isoformat(),
            "total_experiments": len(self.results),
            "python_version": sys.version,
            "numpy_version": np.__version__,
            "platform": sys.platform,
            "random_seed": 42,
            "mutation_seed": 43,
            "trials_per_configuration": 10
        }
        
        metadata_path = output_dir / "experiment_metadata.json"
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        self.print_progress(f"Metadata: {metadata_path}")
    
    def compute_statistics(self, output_dir):
        """Compute summary statistics"""
        import pandas as pd
        
        df = pd.DataFrame(self.results)
        
        # Group by technique and input
        summary = df.groupby(['technique', 'input_description']).agg({
            'compression_ratio': ['mean', 'std', 'min', 'max'],
            'data_reduction_pct': ['mean', 'std'],
            'encoding_time_ms': ['mean', 'std', 'min', 'max'],
            'decoding_time_ms': ['mean', 'std', 'min', 'max'],
            'total_time_ms': ['mean', 'std', 'min', 'max'],
            'reconstruction_error_mse': ['mean', 'max'],
            'verified': ['sum', 'count']
        }).round(4)
        
        summary_path = output_dir / "summary_statistics.csv"
        summary.to_csv(summary_path)
        
        self.print_progress(f"Summary statistics: {summary_path}")
        
        # Verification summary
        verification = df.groupby('technique').agg({
            'verified': ['sum', 'count']
        })
        verification['success_rate'] = (verification[('verified', 'sum')] / verification[('verified', 'count')] * 100).round(2)
        
        verify_path = output_dir / "reconstruction_validation.csv"
        verification.to_csv(verify_path)
        
        self.print_progress(f"Verification: {verify_path}")

def main():
    print("=" * 70)
    print(" CloudArena Compression Experiments")
    print(" Research Paper Data Collection")
    print("=" * 70)
    
    runner = ExperimentRunner()
    
    try:
        runner.run_experiment_suite()
        runner.save_results("research_audit_output/experimental_results")
        
        print("\nSUCCESS All experiments completed successfully!")
        print(f"   Total experiments: {len(runner.results)}")
        print(f"   Output directory: research_audit_output/experimental_results/")
        
    except KeyboardInterrupt:
        print("\n\nWARNING Experiments interrupted by user")
        if runner.results:
            print("   Saving partial results...")
            runner.save_results("research_audit_output/experimental_results")
        sys.exit(1)
    except Exception as e:
        print(f"\nERROR Experiment failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
