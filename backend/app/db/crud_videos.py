"""
EduTube Video CRUD Operations
Section 7.5 from EDUTUBE_PROJECT_DOCUMENTATION.md
"""
from typing import List, Optional
from app.core.database import supabase


async def create_video(video_data: dict) -> dict:
    """Create a new video"""
    result = supabase.table("videos").insert(video_data).execute()
    return result.data[0] if result.data else None


async def get_video_by_id(video_id: str) -> Optional[dict]:
    """Get video by ID"""
    result = supabase.table("videos") \
        .select("*") \
        .eq("id", video_id) \
        .single() \
        .execute()
    return result.data


async def get_videos(
    category: Optional[str] = None,
    difficulty: Optional[str] = None,
    limit: int = 20,
    offset: int = 0
) -> List[dict]:
    """Get videos with optional filters"""
    query = supabase.table("videos").select("*")
    
    if category:
        query = query.eq("category", category)
    if difficulty:
        query = query.eq("difficulty", difficulty)
    
    query = query.order("created_at", desc=True).range(offset, offset + limit - 1)
    result = query.execute()
    return result.data


async def get_videos_count(category: Optional[str] = None) -> int:
    """Get total video count"""
    query = supabase.table("videos").select("id", count="exact")
    if category:
        query = query.eq("category", category)
    result = query.execute()
    return result.count or 0


async def get_videos_by_ids(video_ids: List[str]) -> List[dict]:
    """Get multiple videos by IDs"""
    if not video_ids:
        return []
    result = supabase.table("videos") \
        .select("*") \
        .in_("id", video_ids) \
        .execute()
    return result.data


async def increment_video_views(video_id: str) -> dict:
    """Increment video view count"""
    video = await get_video_by_id(video_id)
    if not video:
        return None
    
    result = supabase.table("videos") \
        .update({"views": video["views"] + 1}) \
        .eq("id", video_id) \
        .execute()
    return result.data[0] if result.data else None


async def update_video_stats(video_id: str, completion_rate: float, quiz_score: float):
    """Update video average stats"""
    video = await get_video_by_id(video_id)
    if not video:
        return None
    
    # Calculate running average
    old_rate = video.get("avg_completion_rate", 0)
    old_score = video.get("avg_quiz_score", 0)
    views = video.get("views", 1)
    
    new_rate = ((old_rate * (views - 1)) + completion_rate) / views
    new_score = ((old_score * (views - 1)) + quiz_score) / views if quiz_score else old_score
    
    result = supabase.table("videos") \
        .update({
            "avg_completion_rate": new_rate,
            "avg_quiz_score": new_score
        }) \
        .eq("id", video_id) \
        .execute()
    return result.data[0] if result.data else None


async def search_videos(query: str, limit: int = 20) -> List[dict]:
    """Search videos by title or tags"""
    result = supabase.table("videos") \
        .select("*") \
        .ilike("title", f"%{query}%") \
        .limit(limit) \
        .execute()
    return result.data
