import hashlib
from rolling_hash import RollingHash

class FileChunker:
    def __init__(self, window_size=48, mask_bits=13):
        """
        mask_bits: Determines the average chunk size. 
                   Average size ~= 2^mask_bits.
                   e.g., 13 bits -> ~8KB average chunk size.
        """
        self.window_size = window_size
        self.mask = (1 << mask_bits) - 1
        self.rolling_hash = RollingHash(window_size)

    def chunk_file(self, file_path):
        """
        Generator that yields chunks from the file.
        Yields: (offset, size, sha256_hash, data)
        """
        with open(file_path, 'rb') as f:
            data = f.read()
        
        # We will process the file in memory for simplicity of this prototype.
        # For very large files, we would read in blocks.
        
        chunk_start = 0
        self.rolling_hash.reset()
        
        # Minimum chunk size to avoid tiny chunks
        min_chunk_size = 2048 
        
        for i, byte in enumerate(data):
            self.rolling_hash.update(byte)
            
            # Check if we hit a cut point
            # We enforce a minimum chunk size to avoid too many small chunks
            current_chunk_len = i - chunk_start + 1
            
            if current_chunk_len >= min_chunk_size:
                if (self.rolling_hash.digest() & self.mask) == 0:
                    # Cut point found
                    chunk_data = data[chunk_start:i+1]
                    sha256 = hashlib.sha256(chunk_data).hexdigest()
                    yield (chunk_start, len(chunk_data), sha256, chunk_data)
                    
                    chunk_start = i + 1
                    self.rolling_hash.reset()
        
        # Yield the last chunk if any data remains
        if chunk_start < len(data):
            chunk_data = data[chunk_start:]
            sha256 = hashlib.sha256(chunk_data).hexdigest()
            yield (chunk_start, len(chunk_data), sha256, chunk_data)
