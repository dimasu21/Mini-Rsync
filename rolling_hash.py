class RollingHash:
    def __init__(self, window_size=48):
        self.window_size = window_size
        self.prime = 31
        self.modulus = 10**9 + 9
        self.current_hash = 0
        self.window = []
        self.power_cache = (self.prime ** (self.window_size - 1)) % self.modulus

    def update(self, byte_val):
        """
        Updates the rolling hash with a new byte.
        """
        # Add new byte to window
        self.window.append(byte_val)

        if len(self.window) > self.window_size:
            # Remove the oldest byte
            old_byte = self.window.pop(0)
            # Remove leading term: hash - (old_byte * prime^(w-1))
            term_to_remove = (old_byte * self.power_cache) % self.modulus
            self.current_hash = (self.current_hash - term_to_remove + self.modulus) % self.modulus
            # Shift left: hash * prime
            self.current_hash = (self.current_hash * self.prime) % self.modulus
            # Add new term: hash + new_byte
            self.current_hash = (self.current_hash + byte_val) % self.modulus
        else:
            # Just build up the hash for the first window_size bytes
            self.current_hash = (self.current_hash * self.prime + byte_val) % self.modulus

    def digest(self):
        return self.current_hash

    def reset(self):
        self.current_hash = 0
        self.window = []
