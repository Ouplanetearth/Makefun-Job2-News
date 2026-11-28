import os
import shutil
import hashlib

def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(base_dir, "entry.png")
    
    if not os.path.exists(src):
        raise FileNotFoundError(f"Source image not found: {src}")

    # Size check (<= 1 MiB)
    file_size = os.path.getsize(src)
    max_size = 1024 * 1024
    if file_size > max_size:
        raise ValueError(f"Image size {file_size} bytes exceeds 1 MiB limit.")

    # Compute SHA-256 hash
    sha256_hash = hashlib.sha256()
    with open(src, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)
    digest = sha256_hash.hexdigest()

    print(f"[Verification] entry.png size: {file_size / 1024:.1f} KB (OK <= 1 MiB)")
    print(f"[Verification] SHA-256: {digest}")

    # Copy to /output/entry.png as requested
    output_dir = "/output"
    try:
        os.makedirs(output_dir, exist_ok=True)
        dst = os.path.join(output_dir, "entry.png")
        shutil.copyfile(src, dst)
        print(f"Copied {src} to {dst}")
    except (OSError, PermissionError) as e:
        # Fallback for read-only local environments like Termux root
        local_output = os.path.join(base_dir, "output")
        os.makedirs(local_output, exist_ok=True)
        dst = os.path.join(local_output, "entry.png")
        shutil.copyfile(src, dst)
        print(f"Copied {src} to {dst} (Fallback due to: {e})")

if __name__ == "__main__":
    main()
