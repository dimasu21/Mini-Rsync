import argparse
import json
import os
import time
from chunker import FileChunker
from store import ChunkStore

def backup(file_path, store_dir, manifest_path):
    print(f"Backing up {file_path}...")
    start_time = time.time()
    
    chunker = FileChunker()
    store = ChunkStore(store_dir)
    
    manifest = []
    total_bytes = 0
    new_bytes = 0
    chunks_count = 0
    new_chunks_count = 0
    
    for offset, size, sha256, data in chunker.chunk_file(file_path):
        _, is_new = store.put(data)
        manifest.append(sha256)
        
        total_bytes += size
        chunks_count += 1
        if is_new:
            new_bytes += size
            new_chunks_count += 1
            
    # Save manifest
    with open(manifest_path, 'w') as f:
        json.dump(manifest, f)
        
    end_time = time.time()
    duration = end_time - start_time
    
    print(f"Backup complete in {duration:.2f}s")
    print(f"Total size: {total_bytes} bytes")
    print(f"Transferred (new): {new_bytes} bytes")
    print(f"Deduplication ratio: {(1 - new_bytes/total_bytes)*100:.1f}% saved")
    print(f"Total chunks: {chunks_count}")
    print(f"New chunks: {new_chunks_count}")
    print(f"Manifest saved to {manifest_path}")

def restore(manifest_path, store_dir, output_file):
    print(f"Restoring from {manifest_path} to {output_file}...")
    start_time = time.time()
    
    store = ChunkStore(store_dir)
    
    with open(manifest_path, 'r') as f:
        manifest = json.load(f)
        
    with open(output_file, 'wb') as f:
        for chunk_hash in manifest:
            data = store.get(chunk_hash)
            if data is None:
                print(f"Error: Chunk {chunk_hash} not found in store!")
                return
            f.write(data)
            
    end_time = time.time()
    duration = end_time - start_time
    print(f"Restore complete in {duration:.2f}s")

def main():
    parser = argparse.ArgumentParser(description="Mini Rsync / Data Deduplication Tool")
    subparsers = parser.add_subparsers(dest="command", required=True)
    
    # Backup command
    backup_parser = subparsers.add_parser("backup", help="Backup a file")
    backup_parser.add_argument("file", help="File to backup")
    backup_parser.add_argument("--store", default="store", help="Directory to store chunks")
    backup_parser.add_argument("--manifest", default="manifest.json", help="Path to save manifest")
    
    # Restore command
    restore_parser = subparsers.add_parser("restore", help="Restore a file")
    restore_parser.add_argument("manifest", help="Manifest file to restore from")
    restore_parser.add_argument("output", help="Output file path")
    restore_parser.add_argument("--store", default="store", help="Directory to read chunks from")
    
    args = parser.parse_args()
    
    if args.command == "backup":
        if not os.path.exists(args.file):
            print(f"Error: File {args.file} does not exist.")
            return
        backup(args.file, args.store, args.manifest)
        
    elif args.command == "restore":
        if not os.path.exists(args.manifest):
            print(f"Error: Manifest {args.manifest} does not exist.")
            return
        restore(args.manifest, args.store, args.output)

if __name__ == "__main__":
    main()
