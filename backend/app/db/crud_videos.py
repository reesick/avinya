from app.core.database import supabase
from app.models.video import VideoResponse, VideoCreate, VideoUpdate
from typing import List, Optional, Dict
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

async def create_video(video_data: VideoCreate, creator_id: Optional[str] = None) -> Optional[VideoResponse]:
    """Create a new video in database"""
    try:
        data = video_data.model_dump()
        if creator_id:
            data["creator"] = creator_id
        data["upload_date"] = datetime.utcnow().isoformat()
        
        response = supabase.table("videos").insert(data).execute()
        
        if response.data:
            logger.info(f"Video created: {video_data.title}")
            return VideoResponse(**response.data[0])
        return None
        
    except Exception as e:
        logger.error(f"Error creating video: {e}")
        raise

async def get_video_by_id(video_id: str) -> Optional[VideoResponse]:
    """Get video by ID"""
    try:
        response = supabase.table("videos")\
            .select("*")\
            .eq("id", video_id)\
            .single()\
            .execute()
        
        if response.data:
            return VideoResponse(**response.data)
        return None
        
    except Exception as e:
        logger.error(f"Error getting video {video_id}: {e}")
        return None

async def get_videos(
    category: Optional[str] = None,
    difficulty: Optional[str] = None,
    tags: Optional[List[str]] = None,
    limit: int = 20,
    offset: int = 0
) -> List[VideoResponse]:
    """Get videos with filters"""
    try:
        query = supabase.table("videos").select("*")
        
        if category:
            query = query.eq("category", category)
        if difficulty:
            query = query.eq("difficulty", difficulty)
        if tags:
            query = query.contains("tags", tags)
        
        query = query.order("created_at", desc=True)\
                     .range(offset, offset + limit - 1)
        
        response = query.execute()
        
        videos = [VideoResponse(**video) for video in response.data]
        return videos
        
    except Exception as e:
        logger.error(f"Error getting videos: {e}")
        return []

async def update_video(video_id: str, update_data: VideoUpdate) -> Optional[VideoResponse]:
    """Update video information"""
    try:
        data = update_data.model_dump(exclude_unset=True)
        data["updated_at"] = datetime.utcnow().isoformat()
        
        response = supabase.table("videos")\
            .update(data)\
            .eq("id", video_id)\
            .execute()
        
        if response.data:
            return VideoResponse(**response.data[0])
        return None
        
    except Exception as e:
        logger.error(f"Error updating video {video_id}: {e}")
        raise

async def increment_video_views(video_id: str) -> bool:
    """Increment video view count"""
    try:
        # Using Supabase's increment function
        response = supabase.rpc(
            "increment_views",
            {"video_id": video_id}
        ).execute()
        
        return True
    except:
        # Fallback: manual update
        try:
            response = supabase.table("videos")\
                .update({"views": supabase.table("videos").select("views").eq("id", video_id).single().execute().data["views"] + 1})\
                .eq("id", video_id)\
                .execute()
            return True
        except Exception as e:
            logger.error(f"Error incrementing views: {e}")
            return False

async def delete_video(video_id: str) -> bool:
    """Delete a video"""
    try:
        response = supabase.table("videos")\
            .delete()\
            .eq("id", video_id)\
            .execute()
        
        return bool(response.data)
        
    except Exception as e:
        logger.error(f"Error deleting video {video_id}: {e}")
        raise

async def search_videos(query: str, limit: int = 10) -> List[VideoResponse]:
    """Search videos by title or description"""
    try:
        response = supabase.table("videos")\
            .select("*")\
            .or_(f"title.ilike.%{query}%,description.ilike.%{query}%")\
            .limit(limit)\
            .execute()
        
        videos = [VideoResponse(**video) for video in response.data]
        return videos
        
    except Exception as e:
        logger.error(f"Error searching videos: {e}")
        return []