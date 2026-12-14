import lz4.frame

class LZ4Codec:
    """LZ4 high-speed lossless compression codec wrapper."""

    @staticmethod
    def compress(data: bytes) -> bytes:
        """Compresses data using LZ4 frame format."""
        return lz4.frame.compress(data)

    @staticmethod
    def decompress(compressed_data: bytes) -> bytes:
        """Decompresses LZ4 frame payload."""
        return lz4.frame.decompress(compressed_data)
