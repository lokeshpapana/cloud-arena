import time
import hashlib
import psutil
import numpy as np
from typing import Dict, Any, List, Optional

from app.compression.zstandard_codec import ZstandardCodec
from app.compression.lz4_codec import LZ4Codec
from app.compression.zip_codec import ZipCodec
from app.compression.delta import DeltaCodec
from app.compression.turboquant import TurboQuantCodec
from app.services.benchmark_engine import BenchmarkEngine

class CompressionLaboratory:
    """
    Controlled research testbed executing compression, delta, and quantization
    techniques under identical input data and network conditions.
    """

    @classmethod
    def _create_reference_state(cls, original: bytes, is_vector: bool) -> bytes:
        """
        Creates a realistic previous game-state frame (t-1) for delta encoding.
        Simulates slight entity movements (5% mutation rate).
        """
        if is_vector:
            arr = np.frombuffer(original, dtype=np.float32).copy()
            # Mutate 5% of vector elements slightly (delta movement)
            mask = np.random.rand(len(arr)) < 0.05
            arr[mask] += np.random.normal(0, 0.1, size=np.sum(mask)).astype(np.float32)
            return arr.tobytes()
        else:
            # Randomly mutate 5% of bytes
            buf = bytearray(original)
            num_mutations = max(1, int(len(buf) * 0.05))
            indices = np.random.choice(len(buf), size=num_mutations, replace=False)
            for idx in indices:
                buf[idx] = (buf[idx] + 1) % 256
            return bytes(buf)

    @classmethod
    def execute_technique(
        cls,
        technique: str,
        original_data: bytes,
        input_desc: str,
        is_vector: bool,
        network_profile: str,
        baseline_time_ms: float
    ) -> Dict[str, Any]:
        """
        Executes an individual optimization technique and measures:
        T_total = T_decision + T_delta + T_encoding + T_transfer + T_decoding + T_reconstruction
        """
        orig_size = len(original_data)
        encoded_data = b""
        reconstructed = b""
        mse = 0.0
        is_lossy = False

        # 1. Decision / Data Inspection Overhead
        t_dec_start = time.perf_counter()
        # Inspection operations
        is_vec_check = TurboQuantCodec.is_vector_compatible(original_data)
        t_decision_ms = round((time.perf_counter() - t_dec_start) * 1000.0, 3)

        # Reference state for delta
        ref_state = cls._create_reference_state(original_data, is_vector) if "delta" in technique else b""

        # 2. Encoding Phase
        t_enc_start = time.perf_counter()

        if technique == "baseline":
            encoded_data = original_data

        elif technique == "delta":
            encoded_data = DeltaCodec.compute_delta(original_data, ref_state)

        elif technique == "turboquant_4bit":
            if not is_vector:
                raise ValueError("TurboQuant 4-bit requires numerical vector data (float32)")
            encoded_data, mse, _ = TurboQuantCodec.quantize(original_data, bits=4)
            is_lossy = True

        elif technique == "turboquant_2bit":
            if not is_vector:
                raise ValueError("TurboQuant 2-bit requires numerical vector data (float32)")
            encoded_data, mse, _ = TurboQuantCodec.quantize(original_data, bits=2)
            is_lossy = True

        elif technique == "zstandard":
            encoded_data = ZstandardCodec.compress(original_data, level=3)

        elif technique == "lz4":
            encoded_data = LZ4Codec.compress(original_data)

        elif technique == "zip":
            encoded_data = ZipCodec.compress(original_data, level=6)

        elif technique == "delta_zstandard":
            delta_bytes = DeltaCodec.compute_delta(original_data, ref_state)
            encoded_data = ZstandardCodec.compress(delta_bytes, level=3)

        elif technique == "delta_lz4":
            delta_bytes = DeltaCodec.compute_delta(original_data, ref_state)
            encoded_data = LZ4Codec.compress(delta_bytes)

        elif technique == "delta_zip":
            delta_bytes = DeltaCodec.compute_delta(original_data, ref_state)
            encoded_data = ZipCodec.compress(delta_bytes, level=6)

        elif technique == "quant_zstandard":
            if not is_vector:
                raise ValueError("TurboQuant + Zstandard requires vector data")
            quant_bytes, mse, _ = TurboQuantCodec.quantize(original_data, bits=2)
            encoded_data = ZstandardCodec.compress(quant_bytes, level=3)
            is_lossy = True

        elif technique == "quant_lz4":
            if not is_vector:
                raise ValueError("TurboQuant + LZ4 requires vector data")
            quant_bytes, mse, _ = TurboQuantCodec.quantize(original_data, bits=2)
            encoded_data = LZ4Codec.compress(quant_bytes)
            is_lossy = True

        elif technique == "delta_quant_zstd":
            if not is_vector:
                raise ValueError("Delta + TurboQuant + Zstandard requires vector data")
            delta_bytes = DeltaCodec.compute_delta(original_data, ref_state)
            # Apply 2-bit quantization on delta floats if aligned
            if len(delta_bytes) % 4 == 0:
                quant_bytes, mse, _ = TurboQuantCodec.quantize(delta_bytes, bits=2)
                encoded_data = ZstandardCodec.compress(quant_bytes, level=3)
            else:
                encoded_data = ZstandardCodec.compress(delta_bytes, level=3)
            is_lossy = True

        elif technique == "adaptive":
            from app.services.adaptive_engine import AdaptiveEngine
            return AdaptiveEngine.run_adaptive(
                original_data=original_data,
                ref_state=ref_state,
                input_desc=input_desc,
                is_vector=is_vector,
                network_profile=network_profile,
                baseline_time_ms=baseline_time_ms
            )

        else:
            raise ValueError(f"Unknown technique: {technique}")

        t_encoding_ms = round((time.perf_counter() - t_enc_start) * 1000.0, 3)
        encoded_size = len(encoded_data)
        compression_ratio = round(orig_size / max(1, encoded_size), 2)

        # 3. Transmission Phase
        t_transfer_ms = BenchmarkEngine.simulate_transfer_time(encoded_size, network_profile)

        # 4. Decoding Phase
        t_dec_start = time.perf_counter()

        if technique == "baseline":
            reconstructed = encoded_data

        elif technique == "delta":
            reconstructed = DeltaCodec.apply_delta(encoded_data, ref_state)

        elif technique == "turboquant_4bit" or technique == "turboquant_2bit":
            reconstructed = TurboQuantCodec.dequantize(encoded_data)

        elif technique == "zstandard":
            reconstructed = ZstandardCodec.decompress(encoded_data)

        elif technique == "lz4":
            reconstructed = LZ4Codec.decompress(encoded_data)

        elif technique == "zip":
            reconstructed = ZipCodec.decompress(encoded_data)

        elif technique == "delta_zstandard":
            d_decomp = ZstandardCodec.decompress(encoded_data)
            reconstructed = DeltaCodec.apply_delta(d_decomp, ref_state)

        elif technique == "delta_lz4":
            d_decomp = LZ4Codec.decompress(encoded_data)
            reconstructed = DeltaCodec.apply_delta(d_decomp, ref_state)

        elif technique == "delta_zip":
            d_decomp = ZipCodec.decompress(encoded_data)
            reconstructed = DeltaCodec.apply_delta(d_decomp, ref_state)

        elif technique == "quant_zstandard":
            q_decomp = ZstandardCodec.decompress(encoded_data)
            reconstructed = TurboQuantCodec.dequantize(q_decomp)

        elif technique == "quant_lz4":
            q_decomp = LZ4Codec.decompress(encoded_data)
            reconstructed = TurboQuantCodec.dequantize(q_decomp)

        elif technique == "delta_quant_zstd":
            z_decomp = ZstandardCodec.decompress(encoded_data)
            if len(z_decomp) % 4 == 0:
                d_decomp = TurboQuantCodec.dequantize(z_decomp)
            else:
                d_decomp = z_decomp
            reconstructed = DeltaCodec.apply_delta(d_decomp, ref_state)

        t_decoding_ms = round((time.perf_counter() - t_dec_start) * 1000.0, 3)

        # 5. Verification & Error Measurement
        verified = False
        if not is_lossy:
            verified = (hashlib.sha256(reconstructed).hexdigest() == hashlib.sha256(original_data).hexdigest())
            mse = 0.0
        else:
            verified = (mse < 0.6)

        # 6. Total Timing & Savings
        total_time_ms = round(t_decision_ms + t_encoding_ms + t_transfer_ms + t_decoding_ms, 3)
        time_saved_ms = round(baseline_time_ms - total_time_ms, 3)
        saving_pct = round(((baseline_time_ms - total_time_ms) / max(0.001, baseline_time_ms)) * 100.0, 2)

        # Resource usage
        cpu_pct = psutil.cpu_percent()
        ram_mb = round(psutil.Process().memory_info().rss / (1024 * 1024), 1)

        result_record = {
            "technique": technique,
            "input_name": input_desc,
            "original_size": orig_size,
            "encoded_size": encoded_size,
            "compression_ratio": compression_ratio,
            "decision_time_ms": t_decision_ms,
            "encoding_time_ms": t_encoding_ms,
            "transfer_time_ms": t_transfer_ms,
            "decoding_time_ms": t_decoding_ms,
            "total_time_ms": total_time_ms,
            "baseline_time_ms": baseline_time_ms,
            "time_saved_ms": time_saved_ms,
            "saving_percentage": saving_pct,
            "cpu_percent": cpu_pct,
            "ram_mb": ram_mb,
            "reconstruction_error": mse,
            "is_lossy": is_lossy,
            "network_profile": network_profile,
            "status": "completed",
            "verified": verified,
            "notes": f"{technique.upper()} on {input_desc} ({network_profile})"
        }

        run_id = BenchmarkEngine.record_run(result_record)
        result_record["run_id"] = run_id
        return result_record

    @classmethod
    def execute_suite(
        cls,
        input_key: str,
        network_profile: str,
        requested_technique: str = "all"
    ) -> Dict[str, Any]:
        """
        Executes controlled comparison runs under identical input and network conditions.
        """
        data_bytes, desc, is_vector = BenchmarkEngine.get_test_payload(input_key)

        # Run Baseline first to determine baseline_time_ms
        t_base_transfer = BenchmarkEngine.simulate_transfer_time(len(data_bytes), network_profile)
        baseline_time_ms = round(t_base_transfer, 3)

        base_res = cls.execute_technique(
            technique="baseline",
            original_data=data_bytes,
            input_desc=desc,
            is_vector=is_vector,
            network_profile=network_profile,
            baseline_time_ms=baseline_time_ms
        )
        baseline_time_ms = base_res["total_time_ms"]

        if requested_technique != "all":
            if requested_technique == "baseline":
                return {"status": "success", "runs": [base_res]}
            single_res = cls.execute_technique(
                technique=requested_technique,
                original_data=data_bytes,
                input_desc=desc,
                is_vector=is_vector,
                network_profile=network_profile,
                baseline_time_ms=baseline_time_ms
            )
            return {"status": "success", "runs": [base_res, single_res]}

        # Full suite of techniques
        tech_list = [
            "delta",
            "zstandard",
            "lz4",
            "zip",
            "delta_zstandard",
            "delta_lz4",
            "delta_zip"
        ]

        # Add vector-specific techniques only when input is compatible vector data
        if is_vector:
            tech_list.extend([
                "turboquant_4bit",
                "turboquant_2bit",
                "quant_zstandard",
                "quant_lz4",
                "delta_quant_zstd"
            ])

        # Add adaptive engine
        tech_list.append("adaptive")

        runs = [base_res]
        for t in tech_list:
            try:
                res = cls.execute_technique(
                    technique=t,
                    original_data=data_bytes,
                    input_desc=desc,
                    is_vector=is_vector,
                    network_profile=network_profile,
                    baseline_time_ms=baseline_time_ms
                )
                runs.append(res)
            except Exception as e:
                print(f"Skipping {t}: {e}")

        # Mark the best technique (minimum total_time_ms that is verified)
        valid_runs = [r for r in runs if r.get("verified")]
        if valid_runs:
            best_run = min(valid_runs, key=lambda r: r["total_time_ms"])
            for r in runs:
                r["is_best"] = (r["run_id"] == best_run["run_id"])

        return {
            "status": "success",
            "input_name": desc,
            "network_profile": network_profile,
            "baseline_time_ms": baseline_time_ms,
            "runs": runs
        }
