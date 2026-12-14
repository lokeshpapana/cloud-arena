import struct
import numpy as np

class DeltaCodec:
    """
    Lossless delta encoder for game state sequences and versioned payloads.
    Computes difference against a reference state.
    Produces highly compressible zero-run representation.
    """

    MAGIC = b"CADEL1"

    @classmethod
    def compute_delta(cls, original: bytes, reference: bytes) -> bytes:
        """
        Computes delta representation between original and reference.
        Format:
        [MAGIC: 6B][ORIG_LEN: 4B uint32][REF_LEN: 4B uint32][XOR_DATA]
        """
        orig_len = len(original)
        ref_len = len(reference)
        min_len = min(orig_len, ref_len)

        # High-performance XOR using numpy
        orig_arr = np.frombuffer(original[:min_len], dtype=np.uint8)
        ref_arr = np.frombuffer(reference[:min_len], dtype=np.uint8)
        xor_part = np.bitwise_xor(orig_arr, ref_arr).tobytes()

        # Tail: if original is longer than reference, append the remaining raw bytes
        tail = original[min_len:] if orig_len > min_len else b""

        header = cls.MAGIC + struct.pack(">II", orig_len, ref_len)
        return header + xor_part + tail

    @classmethod
    def apply_delta(cls, delta: bytes, reference: bytes) -> bytes:
        """
        Reconstructs the original data from delta and reference state.
        Guarantees 100% exact, bit-for-bit lossless reconstruction.
        """
        if not delta.startswith(cls.MAGIC):
            raise ValueError("Invalid delta format: missing magic header")

        orig_len, ref_len = struct.unpack(">II", delta[6:14])
        payload = delta[14:]

        min_len = min(orig_len, len(reference))
        delta_xor = np.frombuffer(payload[:min_len], dtype=np.uint8)
        ref_arr = np.frombuffer(reference[:min_len], dtype=np.uint8)
        reconstructed_part = np.bitwise_xor(delta_xor, ref_arr).tobytes()

        tail = payload[min_len:min_len + (orig_len - min_len)]
        reconstructed = reconstructed_part + tail

        if len(reconstructed) != orig_len:
            raise ValueError(f"Reconstruction size mismatch: expected {orig_len}, got {len(reconstructed)}")

        return reconstructed
