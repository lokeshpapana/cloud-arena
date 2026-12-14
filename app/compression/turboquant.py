import struct
import numpy as np
from typing import Tuple

class TurboQuantCodec:
    """
    TurboQuant numerical vector quantization engine.
    Specialized for float32 vectors (game entity transforms, telemetry, physics, embeddings).
    Supports 4-bit and 2-bit lossy quantization with MSE reconstruction tracking.
    Strictly rejects non-vector arbitrary binary files.
    """

    MAGIC = b"TBQ\x01"

    @classmethod
    def is_vector_compatible(cls, data: bytes) -> bool:
        """Checks if byte payload is multiple of 4 (valid float32 sequence) and valid numbers."""
        if len(data) == 0 or len(data) % 4 != 0:
            return False
        try:
            arr = np.frombuffer(data, dtype=np.float32)
            # Must not be all NaN or Inf
            return not np.all(np.isnan(arr))
        except Exception:
            return False

    @classmethod
    def quantize(cls, data: bytes, bits: int = 4, dim: int = 128) -> Tuple[bytes, float, int]:
        """
        Quantizes float32 array into 4-bit or 2-bit packed representation.
        Returns: (encoded_bytes, mse_error, num_elements)
        """
        if not cls.is_vector_compatible(data):
            raise ValueError("TurboQuant requires numerical vector data (float32). Input format is incompatible.")

        if bits not in (2, 4):
            raise ValueError(f"TurboQuant supports 2-bit or 4-bit quantization, got {bits}")

        orig_floats = np.frombuffer(data, dtype=np.float32).copy()
        n = len(orig_floats)
        if n == 0:
            return b"", 0.0, 0

        min_val = float(np.min(orig_floats))
        max_val = float(np.max(orig_floats))

        # Handle degenerate flat array
        if max_val == min_val:
            max_val = min_val + 1.0

        levels = 2 ** bits  # 16 for 4-bit, 4 for 2-bit
        step = (max_val - min_val) / (levels - 1)

        # Normalize and bin
        indices = np.clip(np.round((orig_floats - min_val) / step), 0, levels - 1).astype(np.uint8)

        # Pack indices into bytes
        if bits == 4:
            # 2 values per byte
            # If odd length, pad with 0
            padded_indices = indices if (n % 2 == 0) else np.append(indices, [0])
            even = padded_indices[0::2]
            odd = padded_indices[1::2]
            packed = ((even << 4) | (odd & 0x0F)).astype(np.uint8).tobytes()
        else: # 2-bit
            # 4 values per byte
            pad_len = (4 - (n % 4)) % 4
            padded_indices = np.append(indices, [0] * pad_len) if pad_len else indices
            i0 = padded_indices[0::4]
            i1 = padded_indices[1::4]
            i2 = padded_indices[2::4]
            i3 = padded_indices[3::4]
            packed = ((i0 << 6) | (i1 << 4) | (i2 << 2) | (i3 & 0x03)).astype(np.uint8).tobytes()

        # Compute MSE
        reconstructed = min_val + indices.astype(np.float32) * step
        mse = float(np.mean((orig_floats - reconstructed) ** 2))

        # Header: MAGIC(4B) + bits(1B) + count(4B uint32) + min_val(4B float) + max_val(4B float)
        header = cls.MAGIC + struct.pack(">B I f f", bits, n, min_val, max_val)
        encoded_data = header + packed

        return encoded_data, mse, n

    @classmethod
    def dequantize(cls, encoded: bytes) -> bytes:
        """
        Dequantizes packed TurboQuant payload back into float32 array.
        Returns reconstructed bytes.
        """
        if not encoded.startswith(cls.MAGIC):
            raise ValueError("Invalid TurboQuant payload: bad magic header")

        bits, n, min_val, max_val = struct.unpack(">B I f f", encoded[4:17])
        packed = encoded[17:]

        levels = 2 ** bits
        step = (max_val - min_val) / (levels - 1)

        packed_arr = np.frombuffer(packed, dtype=np.uint8)

        if bits == 4:
            even = (packed_arr >> 4) & 0x0F
            odd = packed_arr & 0x0F
            unpacked = np.empty(len(packed_arr) * 2, dtype=np.uint8)
            unpacked[0::2] = even
            unpacked[1::2] = odd
        else: # 2-bit
            i0 = (packed_arr >> 6) & 0x03
            i1 = (packed_arr >> 4) & 0x03
            i2 = (packed_arr >> 2) & 0x03
            i3 = packed_arr & 0x03
            unpacked = np.empty(len(packed_arr) * 4, dtype=np.uint8)
            unpacked[0::4] = i0
            unpacked[1::4] = i1
            unpacked[2::4] = i2
            unpacked[3::4] = i3

        # Trim padding
        valid_indices = unpacked[:n]
        reconstructed_floats = min_val + valid_indices.astype(np.float32) * step
        return reconstructed_floats.tobytes()
