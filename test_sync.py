import os
import random
import string
import hashlib
from main import backup, restore
import shutil

def generate_random_file(path, size):
    with open(path, 'wb') as f:
        f.write(os.urandom(size))

def calculate_file_hash(path):
    sha256 = hashlib.sha256()
    with open(path, 'rb') as f:
        while True:
            data = f.read(65536)
            if not data:
                break
            sha256.update(data)
    return sha256.hexdigest()

def test_deduplication():
    print("=== Starting Deduplication Test ===")
    
    # Setup
    test_dir = "test_data"
    if os.path.exists(test_dir):
        shutil.rmtree(test_dir)
    os.makedirs(test_dir)
    
    original_file = os.path.join(test_dir, "original.bin")
    modified_file = os.path.join(test_dir, "modified.bin")
    restored_file = os.path.join(test_dir, "restored.bin")
    store_dir = os.path.join(test_dir, "store")
    manifest_1 = os.path.join(test_dir, "manifest_1.json")
    manifest_2 = os.path.join(test_dir, "manifest_2.json")
    
    # 1. Create original file (100KB)
    print("\n[1] Generating original file (100KB)...")
    generate_random_file(original_file, 100 * 1024)
    original_hash = calculate_file_hash(original_file)
    
    # 2. Backup original file
    print("\n[2] Backing up original file...")
    backup(original_file, store_dir, manifest_1)
    
    # 3. Create modified file (Insert 100 bytes at start)
    print("\n[3] Creating modified file (Insert 100 bytes at start)...")
    with open(original_file, 'rb') as f:
        content = f.read()
    
    prefix = os.urandom(100)
    with open(modified_file, 'wb') as f:
        f.write(prefix + content)
        
    modified_hash = calculate_file_hash(modified_file)
    
    # 4. Backup modified file
    print("\n[4] Backing up modified file...")
    backup(modified_file, store_dir, manifest_2)
    
    # 5. Restore modified file
    print("\n[5] Restoring modified file...")
    restore(manifest_2, store_dir, restored_file)
    
    # 6. Verify integrity
    print("\n[6] Verifying integrity...")
    restored_hash = calculate_file_hash(restored_file)
    
    if restored_hash == modified_hash:
        print("SUCCESS: Restored file matches modified file!")
    else:
        print("FAILURE: Restored file hash mismatch!")
        print(f"Expected: {modified_hash}")
        print(f"Got:      {restored_hash}")

if __name__ == "__main__":
    test_deduplication()
