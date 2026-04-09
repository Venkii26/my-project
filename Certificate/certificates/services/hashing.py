import hashlib

def hash_file(file_obj):
    sha256_hash = hashlib.sha256()
    # Read file in chunks
    for byte_block in iter(lambda: file_obj.read(4096), b""):
        sha256_hash.update(byte_block)
    # Reset file pointer so it can be saved/read again
    file_obj.seek(0)
    return "0x" + sha256_hash.hexdigest()
