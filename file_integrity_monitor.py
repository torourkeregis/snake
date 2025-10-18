import hashlib
import json
import os
from datetime import datetime
from pathlib import Path

def calculate_sha256(filepath):
    """Calculate SHA-256 hash of a file."""
    sha256_hash = hashlib.sha256()
    try:
        with open(filepath, "rb") as f:
            # Read file in chunks to handle large files efficiently
            for chunk in iter(lambda: f.read(4096), b""):
                sha256_hash.update(chunk)
        return sha256_hash.hexdigest()
    except Exception as e:
        print(f"Error reading {filepath}: {e}")
        return None

def scan_directory(directory):
    """Scan directory and create hash dictionary for all files."""
    hashes = {}
    directory_path = Path(directory)
    
    if not directory_path.exists():
        print(f"Error: Directory '{directory}' does not exist.")
        return None
    
    print(f"Scanning directory: {directory}")
    file_count = 0
    
    for root, dirs, files in os.walk(directory):
        for filename in files:
            filepath = Path(root) / filename
            relative_path = filepath.relative_to(directory_path)
            
            file_hash = calculate_sha256(filepath)
            if file_hash:
                hashes[str(relative_path)] = file_hash
                file_count += 1
                print(f"  Hashed: {relative_path}")
    
    print(f"Total files hashed: {file_count}")
    return hashes

def save_hashes(hashes, hash_file):
    """Save hashes to JSON file."""
    data = {
        "timestamp": datetime.now().isoformat(),
        "hashes": hashes
    }
    try:
        with open(hash_file, 'w') as f:
            json.dump(data, f, indent=2)
        print(f"\nHashes saved to: {hash_file}")
    except Exception as e:
        print(f"Error saving hashes: {e}")

def load_hashes(hash_file):
    """Load hashes from JSON file."""
    try:
        with open(hash_file, 'r') as f:
            data = json.load(f)
        return data.get("hashes", {}), data.get("timestamp", "Unknown")
    except FileNotFoundError:
        return None, None
    except Exception as e:
        print(f"Error loading hashes: {e}")
        return None, None

def compare_hashes(old_hashes, new_hashes, log_file):
    """Compare old and new hashes, log any changes."""
    changes = {
        "modified": [],
        "added": [],
        "deleted": []
    }
    
    # Check for modified and deleted files
    for filepath, old_hash in old_hashes.items():
        if filepath in new_hashes:
            if new_hashes[filepath] != old_hash:
                changes["modified"].append(filepath)
        else:
            changes["deleted"].append(filepath)
    
    # Check for new files
    for filepath in new_hashes:
        if filepath not in old_hashes:
            changes["added"].append(filepath)
    
    # Log changes
    if any(changes.values()):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(log_file, 'a') as f:
            f.write(f"\n{'='*70}\n")
            f.write(f"File Integrity Check - {timestamp}\n")
            f.write(f"{'='*70}\n")
            
            if changes["modified"]:
                f.write(f"\nMODIFIED FILES ({len(changes['modified'])}):\n")
                for filepath in changes["modified"]:
                    f.write(f"  - {filepath}\n")
                    f.write(f"    Old: {old_hashes[filepath]}\n")
                    f.write(f"    New: {new_hashes[filepath]}\n")
            
            if changes["added"]:
                f.write(f"\nADDED FILES ({len(changes['added'])}):\n")
                for filepath in changes["added"]:
                    f.write(f"  + {filepath}\n")
                    f.write(f"    Hash: {new_hashes[filepath]}\n")
            
            if changes["deleted"]:
                f.write(f"\nDELETED FILES ({len(changes['deleted'])}):\n")
                for filepath in changes["deleted"]:
                    f.write(f"  - {filepath}\n")
        
        print(f"\nCHANGES DETECTED!")
        print(f"Modified: {len(changes['modified'])}")
        print(f"Added: {len(changes['added'])}")
        print(f"Deleted: {len(changes['deleted'])}")
        print(f"Details logged to: {log_file}")
        
        return True
    else:
        print("\nNo changes detected. All files match previous hashes.")
        return False

def main():
    # Configuration
    WEB_SERVER_DIR = r"C:\Users\Thomas\file_integrity"  # Change to your web server directory
    HASH_FILE = "file_hashes.json"
    LOG_FILE = "integrity_log.txt"
    
    print("="*70)
    print("File Integrity Monitor - SHA-256")
    print("="*70)
    
    # Load existing hashes if available
    old_hashes, old_timestamp = load_hashes(HASH_FILE)
    
    if old_hashes:
        print(f"\nPrevious hash file found (from {old_timestamp})")
        print("Comparing with current state...\n")
    else:
        print("\nNo previous hash file found. Creating initial baseline...\n")
    
    # Scan current directory
    new_hashes = scan_directory(WEB_SERVER_DIR)
    
    if new_hashes is None:
        return
    
    # Compare and log if previous hashes exist
    if old_hashes:
        compare_hashes(old_hashes, new_hashes, LOG_FILE)
    
    # Save new hashes
    save_hashes(new_hashes, HASH_FILE)
    
    print("\nDone!")

if __name__ == "__main__":
    main()
