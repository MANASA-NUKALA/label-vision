"""Utility functions"""
import os
from pathlib import Path
import hashlib
from app.core.config import settings

def get_file_hash(file_path: str) -> str:
    """Calculate SHA256 hash of a file"""
    sha256_hash = hashlib.sha256()
    with open(file_path, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)
    return sha256_hash.hexdigest()

def validate_image_file(file_path: str) -> bool:
    """Validate if file is a valid image"""
    valid_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp'}
    path = Path(file_path)
    return path.suffix.lower() in valid_extensions

def cleanup_temp_files(directory: str):
    """Clean up temporary files"""
    try:
        for file in Path(directory).glob("*_temp*"):
            file.unlink()
    except Exception as e:
        pass
