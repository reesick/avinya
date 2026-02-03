from fastapi import APIRouter, HTTPException, status, Depends, UploadFile, File, Form
from typing import List, Optional
import logging
from app.core.database import supabase
from app.models.video import VideoResponse, VideoCreate, VideoUpdate, VideoUploadRequest
from app.db.crud_videos import (
    create_video, get_video_by_id, get_videos, 
    update_video, delete_video, search_videos, increment_video_views
)
from app.core.security import get_current_user
from app.services.video_service import upload_video_to_storage, generate_thumbnail
import json

router = APIRouter()
logger = logging.getLogger(__name__)

@router.get("/test-connection")
async def test_video_connection():
    """Test if videos table is accessible"""
    try:
        response = supabase.table("videos").select("count", count="exact").execute()
        return {
            "status": "connected",
            "video_count": response.count if hasattr(response, 'count') else 0,
            "message": "Videos table is accessible"
        }
    except Exception as e:
        logger.error(f"Videos table error: {e}")
        return {
            "status": "error",
            "message": str(e)
        }

@router.post("/upload", response_model=VideoResponse, status_code=status.HTTP_201_CREATED)
async def upload_video(
    title: str = Form(...),
    description: Optional[str] = Form(None),
    category: str = Form(...),
    tags: str = Form("[]"),  # JSON string of tags
    difficulty: str = Form("beginner"),
    video_file: UploadFile = File(...),
    thumbnail_file: Optional[UploadFile] = File(None),
    current_user: str = Depends(get_current_user)
):
    """Upload a new video"""
    try:
        # Parse tags from JSON string
        try:
            tags_list = json.loads(tags)
            if not isinstance(tags_list, list):
                tags_list = []
        except:
            tags_list = []
        
        # Upload video to Supabase Storage
        video_url = await upload_video_to_storage(
            file=video_file,
            user_id=current_user,
            filename=video_file.filename
        )
        
        # Upload thumbnail if provided
        thumbnail_url = None
        if thumbnail_file:
            thumbnail_url = await upload_video_to_storage(
                file=thumbnail_file,
                user_id=current_user,
                filename=thumbnail_file.filename,
                is_thumbnail=True
            )
        else:
            # Generate thumbnail from video (first frame)
            thumbnail_url = await generate_thumbnail(video_url)
        
        # Create video data
        video_data = VideoCreate(
            title=title,
            description=description,
            category=category,
            tags=tags_list,
            difficulty=difficulty,
            video_url=video_url,
            thumbnail_url=thumbnail_url,
            duration=600  # Default 10 minutes - TODO: extract actual duration using ffmpeg
        )
        
        # Save to database
        video = await create_video(video_data, creator_id=current_user)
        
        if not video:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create video"
            )
        
        return video
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Upload error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )

@router.get("/", response_model=List[VideoResponse])
async def list_videos(
    category: Optional[str] = None,
    difficulty: Optional[str] = None,
    tags: Optional[str] = None,
    limit: int = 20,
    offset: int = 0
):
    """Get list of videos with filters"""
    try:
        tags_list = json.loads(tags) if tags else None
        
        videos = await get_videos(
            category=category,
            difficulty=difficulty,
            tags=tags_list,
            limit=limit,
            offset=offset
        )
        
        return videos
        
    except Exception as e:
        logger.error(f"List videos error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )

@router.get("/{video_id}", response_model=VideoResponse)
async def get_video(video_id: str):
    """Get video by ID"""
    try:
        video = await get_video_by_id(video_id)
        
        if not video:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Video not found"
            )
        
        # Increment view count
        await increment_video_views(video_id)
        
        return video
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get video error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )

@router.put("/{video_id}", response_model=VideoResponse)
async def update_video_endpoint(
    video_id: str,
    update_data: VideoUpdate,
    current_user: str = Depends(get_current_user)
):
    """Update video information"""
    try:
        # Check if video exists and user owns it
        video = await get_video_by_id(video_id)
        if not video:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Video not found"
            )
        
        # TODO: Add ownership check (if video.creator != current_user)
        
        updated_video = await update_video(video_id, update_data)
        
        if not updated_video:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update video"
            )
        
        return updated_video
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Update video error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )

@router.delete("/{video_id}")
async def delete_video_endpoint(
    video_id: str,
    current_user: str = Depends(get_current_user)
):
    """Delete a video"""
    try:
        # Check if video exists and user owns it
        video = await get_video_by_id(video_id)
        if not video:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Video not found"
            )
        
        # TODO: Add ownership check
        
        success = await delete_video(video_id)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to delete video"
            )
        
        return {"message": "Video deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Delete video error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )

@router.get("/search/{query}", response_model=List[VideoResponse])
async def search_videos_endpoint(query: str, limit: int = 10):
    """Search videos by title or description"""
    try:
        videos = await search_videos(query, limit)
        return videos
    except Exception as e:
        logger.error(f"Search error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )