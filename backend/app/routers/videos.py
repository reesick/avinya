"""
EduTube Videos Router - Production-Ready with Supabase Storage
Section 5.2 from EDUTUBE_PROJECT_DOCUMENTATION.md
"""
from fastapi import APIRouter, HTTPException, status, Depends, UploadFile, File, Form
from typing import List, Optional
from app.models.video import VideoResponse, VideoDetail, VideoListResponse
from app.core.security import get_current_user
from app.db.crud_videos import (
    create_video, get_video_by_id, get_videos, get_videos_count,
    increment_video_views, search_videos
)
from app.services.storage_service import upload_video_to_storage, upload_thumbnail_to_storage

router = APIRouter()


@router.post("/upload", response_model=VideoDetail)
async def upload_video(
    title: str = Form(...),
    description: str = Form(""),
    category: str = Form(...),
    difficulty: str = Form(...),
    tags: str = Form(""),  # Comma-separated
    duration: int = Form(...),
    video_file: Optional[UploadFile] = File(None),
    thumbnail_file: Optional[UploadFile] = File(None),
    video_url: Optional[str] = Form(None),  # Alternative: provide URL directly
    thumbnail_url: Optional[str] = Form(None),  # Alternative: provide URL directly
    creator: Optional[str] = Form(None),
    current_user: str = Depends(get_current_user)
):
    """
    POST /videos/upload
    Section 5.2 - Upload Video with Supabase Storage
    
    Supports two modes:
    1. File upload: Send video_file and thumbnail_file
    2. URL mode: Send video_url and thumbnail_url (for YouTube/external links)
    """
    # Handle video - either file upload or URL
    final_video_url = video_url
    if video_file and video_file.filename:
        final_video_url = await upload_video_to_storage(video_file, current_user)
    
    if not final_video_url:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Either video_file or video_url is required"
        )
    
    # Handle thumbnail - either file upload or URL
    final_thumbnail_url = thumbnail_url
    if thumbnail_file and thumbnail_file.filename:
        final_thumbnail_url = await upload_thumbnail_to_storage(thumbnail_file, current_user)
    
    # Parse tags
    tag_list = [t.strip() for t in tags.split(",") if t.strip()] if tags else []
    
    # Create video record in database
    video_data = {
        "title": title,
        "description": description,
        "category": category,
        "difficulty": difficulty,
        "tags": tag_list,
        "duration": duration,
        "video_url": final_video_url,
        "thumbnail_url": final_thumbnail_url,
        "creator": creator or "Anonymous"
    }
    
    video = await create_video(video_data)
    
    if not video:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create video"
        )
    
    return VideoDetail(
        video_id=video["id"],
        title=video["title"],
        description=video.get("description"),
        creator=video.get("creator"),
        category=video["category"],
        tags=video.get("tags", []),
        duration=video["duration"],
        video_url=video["video_url"],
        thumbnail_url=video.get("thumbnail_url"),
        views=video.get("views", 0),
        avg_completion_rate=video.get("avg_completion_rate", 0.0),
        avg_quiz_score=video.get("avg_quiz_score", 0.0),
        upload_date=video.get("upload_date")
    )


@router.get("/", response_model=VideoListResponse)
async def list_videos(
    category: Optional[str] = None,
    difficulty: Optional[str] = None,
    limit: int = 20,
    offset: int = 0
):
    """
    GET /videos
    Section 5.2 - List Videos with filters
    """
    videos = await get_videos(category=category, difficulty=difficulty, limit=limit, offset=offset)
    total = await get_videos_count(category=category)
    
    video_responses = [
        VideoResponse(
            video_id=v["id"],
            title=v["title"],
            creator=v.get("creator"),
            category=v["category"],
            duration=v["duration"],
            views=v.get("views", 0),
            thumbnail_url=v.get("thumbnail_url"),
            difficulty=v["difficulty"]
        )
        for v in videos
    ]
    
    return VideoListResponse(videos=video_responses, total=total)


@router.get("/search")
async def search(q: str, limit: int = 20):
    """Search videos by title"""
    videos = await search_videos(q, limit)
    return {"videos": videos, "total": len(videos)}


@router.get("/{video_id}", response_model=VideoDetail)
async def get_video(video_id: str):
    """
    GET /videos/{video_id}
    Section 5.2 - Get Video Details
    """
    video = await get_video_by_id(video_id)
    
    if not video:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Video not found"
        )
    
    # Increment view count
    await increment_video_views(video_id)
    
    return VideoDetail(
        video_id=video["id"],
        title=video["title"],
        description=video.get("description"),
        creator=video.get("creator"),
        category=video["category"],
        tags=video.get("tags", []),
        duration=video["duration"],
        video_url=video["video_url"],
        thumbnail_url=video.get("thumbnail_url"),
        views=video.get("views", 0) + 1,
        avg_completion_rate=video.get("avg_completion_rate", 0.0),
        avg_quiz_score=video.get("avg_quiz_score", 0.0),
        upload_date=video.get("upload_date")
    )
