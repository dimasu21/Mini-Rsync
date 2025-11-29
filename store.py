import os
import hashlib

class ChunkStore:
    def __init__(self, store_dir="store"):
        self.store_dir = store_dir
        if not os.path.exists(self.store_dir):
            os.makedirs(self.store_dir)

    def put(self, chunk_data):
        """
        Saves chunk data to the store.
        Returns the SHA256 hash of the chunk.
        """
        sha256 = hashlib.sha256(chunk_data).hexdigest()
        chunk_path = os.path.join(self.store_dir, sha256)
        
        if not os.path.exists(chunk_path):
            with open(chunk_path, 'wb') as f:
                f.write(chunk_data)
            return sha256, True # True means new chunk stored
        
        return sha256, False # False means chunk already existed

    def get(self, chunk_hash):
        """
        Retrieves chunk data from the store.
        """
        chunk_path = os.path.join(self.store_dir, chunk_hash)
        if os.path.exists(chunk_path):
            with open(chunk_path, 'rb') as f:
                return f.read()
        return None

    def has(self, chunk_hash):
        chunk_path = os.path.join(self.store_dir, chunk_hash)
        return os.path.exists(chunk_path)
