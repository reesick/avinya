"""
EduTube File Handler
"""
import uuid
from typing import Optional
from fastapi import UploadFile


async def save_upload_file(
    file: UploadFile,
    destination: str
) -> str:
    """Save uploaded file and return path"""
    # Generate unique filename
    ext = file.filename.split(".")[-1] if "." in file.filename else ""
    filename = f"{uuid.uuid4()}.{ext}"
    filepath = f"{destination}/{filename}"
    
    # Read and save file
    content = await file.read()
    with open(filepath, "wb") as f:
        f.write(content)
    
    return filepath


def get_file_extension(filename: str) -> str:
    """Get file extension"""
    return filename.split(".")[-1].lower() if "." in filename else ""


def is_video_file(filename: str) -> bool:
    """Check if file is a video"""
    video_extensions = ["mp4", "webm", "avi", "mov", "mkv"]
    return get_file_extension(filename) in video_extensions


def is_image_file(filename: str) -> bool:
    """Check if file is an image"""
    image_extensions = ["jpg", "jpeg", "png", "gif", "webp"]
    return get_file_extension(filename) in image_extensions
