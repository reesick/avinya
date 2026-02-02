"""
EduTube Storage Service - Production-Ready Supabase Storage Integration
Handles video and thumbnail uploads to Supabase Storage
"""
import uuid
from typing import Optional, Tuple
from fastapi import UploadFile, HTTPException, status
from app.core.database import supabase
from app.core.config import settings


# Allowed file types
VIDEO_EXTENSIONS = {"mp4", "webm", "mov", "avi", "mkv"}
IMAGE_EXTENSIONS = {"jpg", "jpeg", "png", "gif", "webp"}
MAX_VIDEO_SIZE = 500 * 1024 * 1024  # 500MB
MAX_IMAGE_SIZE = 10 * 1024 * 1024   # 10MB


def get_file_extension(filename: str) -> str:
    """Extract file extension from filename"""
    return filename.split(".")[-1].lower() if "." in filename else ""


def validate_video_file(file: UploadFile) -> Tuple[bool, str]:
    """Validate video file type and size"""
    ext = get_file_extension(file.filename)
    if ext not in VIDEO_EXTENSIONS:
        return False, f"Invalid video format. Allowed: {', '.join(VIDEO_EXTENSIONS)}"
    return True, ""


def validate_image_file(file: UploadFile) -> Tuple[bool, str]:
    """Validate image file type and size"""
    ext = get_file_extension(file.filename)
    if ext not in IMAGE_EXTENSIONS:
        return False, f"Invalid image format. Allowed: {', '.join(IMAGE_EXTENSIONS)}"
    return True, ""


async def upload_video_to_storage(
    file: UploadFile,
    user_id: str
) -> str:
    """
    Upload video file to Supabase Storage
    Returns the public URL of the uploaded video
    """
    # Validate file
    is_valid, error = validate_video_file(file)
    if not is_valid:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error)
    
    # Generate unique filename
    ext = get_file_extension(file.filename)
    unique_filename = f"{user_id}/{uuid.uuid4()}.{ext}"
    
    # Read file content
    content = await file.read()
    
    # Check file size
    if len(content) > MAX_VIDEO_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Video too large. Max size: {MAX_VIDEO_SIZE // (1024*1024)}MB"
        )
    
    # Upload to Supabase Storage
    try:
        result = supabase.storage.from_("videos").upload(
            path=unique_filename,
            file=content,
            file_options={"content-type": file.content_type or "video/mp4"}
        )
        
        # Get public URL
        public_url = supabase.storage.from_("videos").get_public_url(unique_filename)
        return public_url
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to upload video: {str(e)}"
        )


async def upload_thumbnail_to_storage(
    file: UploadFile,
    user_id: str
) -> str:
    """
    Upload thumbnail image to Supabase Storage
    Returns the public URL of the uploaded thumbnail
    """
    # Validate file
    is_valid, error = validate_image_file(file)
    if not is_valid:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error)
    
    # Generate unique filename
    ext = get_file_extension(file.filename)
    unique_filename = f"{user_id}/{uuid.uuid4()}.{ext}"
    
    # Read file content
    content = await file.read()
    
    # Check file size
    if len(content) > MAX_IMAGE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Image too large. Max size: {MAX_IMAGE_SIZE // (1024*1024)}MB"
        )
    
    # Upload to Supabase Storage
    try:
        result = supabase.storage.from_("thumbnails").upload(
            path=unique_filename,
            file=content,
            file_options={"content-type": file.content_type or "image/jpeg"}
        )
        
        # Get public URL
        public_url = supabase.storage.from_("thumbnails").get_public_url(unique_filename)
        return public_url
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to upload thumbnail: {str(e)}"
        )


async def delete_from_storage(bucket: str, file_path: str) -> bool:
    """Delete a file from Supabase Storage"""
    try:
        supabase.storage.from_(bucket).remove([file_path])
        return True
    except Exception:
        return False


def get_storage_path_from_url(url: str, bucket: str) -> Optional[str]:
    """Extract storage path from public URL"""
    try:
        # URL format: https://{project}.supabase.co/storage/v1/object/public/{bucket}/{path}
        marker = f"/object/public/{bucket}/"
        if marker in url:
            return url.split(marker)[1]
    except Exception:
        pass
    return None
