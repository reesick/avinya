import aiofiles
import os
from fastapi import UploadFile
from app.core.database import supabase
from app.core.config import settings
import uuid
import logging
from typing import Optional

logger = logging.getLogger(__name__)

async def upload_video_to_storage(
    file: UploadFile, 
    user_id: str, 
    filename: str,
    is_thumbnail: bool = False
) -> str:
    """Upload video or thumbnail to Supabase Storage"""
    try:
        # Generate unique filename
        file_ext = os.path.splitext(filename)[1]
        unique_filename = f"{uuid.uuid4()}{file_ext}"
        
        # Determine bucket
        bucket = "thumbnails" if is_thumbnail else "videos"
        
        # Read file content
        content = await file.read()
        
        # Reset file position for potential re-upload
        await file.seek(0)
        
        logger.info(f"Uploading {filename} ({len(content)} bytes) to {bucket}/{unique_filename}")
        
        # Upload to Supabase Storage
        try:
            response = supabase.storage.from_(bucket).upload(
                unique_filename,
                content,
                file_options={"content-type": file.content_type or "application/octet-stream"}
            )
            logger.info(f"Upload response: {response}")
        except Exception as storage_error:
            logger.error(f"Supabase storage error: {storage_error}")
            raise ValueError(f"Failed to upload to {bucket}. Make sure the bucket exists in Supabase Storage.")
        
        # Get public URL
        try:
            public_url = supabase.storage.from_(bucket).get_public_url(unique_filename)
            logger.info(f"Public URL: {public_url}")
            return public_url
        except Exception as url_error:
            logger.error(f"Error getting public URL: {url_error}")
            # Return a constructed URL if get_public_url fails
            return f"{settings.SUPABASE_URL}/storage/v1/object/public/{bucket}/{unique_filename}"
        
    except Exception as e:
        logger.error(f"Storage upload error: {e}", exc_info=True)
        raise

async def generate_thumbnail(video_url: str) -> str:
    """Generate thumbnail from video (simplified version)"""
    # For now, return a placeholder
    # In production, use a video processing library like moviepy or ffmpeg
    return "https://via.placeholder.com/320x180.png?text=Video+Thumbnail"

def get_video_duration(video_path: str) -> int:
    """Get video duration in seconds (placeholder)"""
    # In production, extract using moviepy or ffmpeg
    return 600  # Default 10 minutes