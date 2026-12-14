import zstandard as zstd
from typing import Tuple

class ZstandardCodec:
    """Zstandard lossless compression codec wrapper."""

    @staticmethod
    def compress(data: bytes, level: int = 3) -> bytes:
        """Compresses data with configurable compression level (1-22)."""
        cctx = zstd.ZstdCompressor(level=level)
        return cctx.compress(data)

    @staticmethod
    def decompress(compressed_data: bytes) -> bytes:
        """Decompresses zstandard payload."""
        dctx = zstd.ZstdDecompressor()
        return dctx.decompress(compressed_data)
