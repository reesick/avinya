"""
EduTube Interaction CRUD Operations
Section 7.5 from EDUTUBE_PROJECT_DOCUMENTATION.md
"""
from typing import List, Optional
from app.core.database import supabase


async def log_watch_interaction(interaction_data: dict) -> dict:
    """
    Log a watch interaction
    Section 7.5 - log_watch_interaction
    """
    # Check if interaction already exists (upsert)
    existing = supabase.table("user_video_interactions") \
        .select("*") \
        .eq("user_id", interaction_data["user_id"]) \
        .eq("video_id", interaction_data["video_id"]) \
        .execute()
    
    if existing.data:
        # Update existing interaction
        result = supabase.table("user_video_interactions") \
            .update({
                "watch_duration": interaction_data["watch_duration"],
                "completion_percentage": interaction_data["completion_percentage"],
                "updated_at": "now()"
            }) \
            .eq("user_id", interaction_data["user_id"]) \
            .eq("video_id", interaction_data["video_id"]) \
            .execute()
    else:
        # Insert new interaction
        result = supabase.table("user_video_interactions") \
            .insert(interaction_data) \
            .execute()
    
    return result.data[0] if result.data else None


async def update_interaction_quiz_score(user_id: str, video_id: str, quiz_score: float) -> dict:
    """Update quiz score for an interaction"""
    result = supabase.table("user_video_interactions") \
        .update({"quiz_score": quiz_score}) \
        .eq("user_id", user_id) \
        .eq("video_id", video_id) \
        .execute()
    return result.data[0] if result.data else None


async def update_interaction_like(user_id: str, video_id: str, liked: bool) -> dict:
    """Update like status for an interaction"""
    result = supabase.table("user_video_interactions") \
        .update({"liked": liked}) \
        .eq("user_id", user_id) \
        .eq("video_id", video_id) \
        .execute()
    return result.data[0] if result.data else None


async def get_user_interactions(user_id: str, limit: int = 100) -> List[dict]:
    """
    Get user's watch history
    Section 7.5 - get_user_interactions
    """
    result = supabase.table("user_video_interactions") \
        .select("*") \
        .eq("user_id", user_id) \
        .order("watched_at", desc=True) \
        .limit(limit) \
        .execute()
    return result.data


async def get_interaction(user_id: str, video_id: str) -> Optional[dict]:
    """Get specific interaction"""
    result = supabase.table("user_video_interactions") \
        .select("*") \
        .eq("user_id", user_id) \
        .eq("video_id", video_id) \
        .single() \
        .execute()
    return result.data


async def get_all_interactions(limit: int = 1000) -> List[dict]:
    """Get all interactions for ML training"""
    result = supabase.table("user_video_interactions") \
        .select("user_id, video_id, engagement_score") \
        .order("watched_at", desc=True) \
        .limit(limit) \
        .execute()
    return result.data


async def get_high_engagement_videos(user_ids: List[str], min_score: float = 0.7) -> List[dict]:
    """Get videos with high engagement from specific users"""
    result = supabase.table("user_video_interactions") \
        .select("video_id, engagement_score") \
        .in_("user_id", user_ids) \
        .gte("engagement_score", min_score) \
        .execute()
    return result.data
