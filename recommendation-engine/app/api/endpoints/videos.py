from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional
from app.database.data_loader import DataLoader

router = APIRouter()

def get_data_loader():
    return DataLoader()

@router.get("/")
async def get_videos(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    category: Optional[str] = None,
    difficulty: Optional[str] = None,
    data_loader: DataLoader = Depends(get_data_loader)
):
    """Get videos with optional filtering"""
    try:
        all_videos = await data_loader.get_all_videos()
        
        # Apply filters
        filtered_videos = all_videos
        
        if category:
            filtered_videos = [v for v in filtered_videos if v.category.lower() == category.lower()]
        
        if difficulty:
            filtered_videos = [v for v in filtered_videos if v.difficulty.value == difficulty]
        
        # Apply pagination
        paginated_videos = filtered_videos[offset:offset + limit]
        
        return {
            "videos": [video.dict() for video in paginated_videos],
            "total": len(filtered_videos),
            "limit": limit,
            "offset": offset
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{video_id}")
async def get_video_by_id(
    video_id: str,
    data_loader: DataLoader = Depends(get_data_loader)
):
    """Get a specific video by ID"""
    try:
        video = await data_loader.get_video_by_id(video_id)
        if not video:
            raise HTTPException(status_code=404, detail=f"Video {video_id} not found")
        return video.dict()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))