import zlib

class ZipCodec:
    """Standard Deflate (ZIP algorithm) lossless compression codec."""

    @staticmethod
    def compress(data: bytes, level: int = 6) -> bytes:
        """Compresses data using Deflate."""
        return zlib.compress(data, level=level)

    @staticmethod
    def decompress(compressed_data: bytes) -> bytes:
        """Decompresses Deflate data."""
        return zlib.decompress(compressed_data)
