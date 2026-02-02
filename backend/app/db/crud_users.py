"""
EduTube User CRUD Operations
Section 7.5 from EDUTUBE_PROJECT_DOCUMENTATION.md
"""
from typing import Optional, Dict, Any
from app.core.database import supabase


async def create_user_profile(user_id: str, profile_data: dict) -> dict:
    """Create a new user profile after signup"""
    data = {
        "user_id": user_id,
        "full_name": profile_data.get("full_name"),
        "interests": profile_data.get("interests", []),
        "goals": profile_data.get("goals"),
        "skill_level": {},
        "preferred_duration": profile_data.get("preferred_duration"),
        "total_watch_time": 0,
        "videos_completed": 0
    }
    result = supabase.table("user_profiles").insert(data).execute()
    return result.data[0] if result.data else None


async def get_user_profile(user_id: str) -> Optional[dict]:
    """Get user profile by auth user_id"""
    result = supabase.table("user_profiles") \
        .select("*") \
        .eq("user_id", user_id) \
        .single() \
        .execute()
    return result.data


async def get_user_profile_by_id(profile_id: str) -> Optional[dict]:
    """Get user profile by profile id"""
    result = supabase.table("user_profiles") \
        .select("*") \
        .eq("id", profile_id) \
        .single() \
        .execute()
    return result.data


async def update_user_profile(user_id: str, update_data: dict) -> dict:
    """Update user profile"""
    result = supabase.table("user_profiles") \
        .update(update_data) \
        .eq("user_id", user_id) \
        .execute()
    return result.data[0] if result.data else None


async def update_skill_level(user_id: str, topic: str, score: float) -> dict:
    """Update user's skill level for a specific topic"""
    profile = await get_user_profile(user_id)
    if not profile:
        return None
    
    skill_level = profile.get("skill_level", {})
    # Average with existing score if present
    if topic in skill_level:
        skill_level[topic] = (skill_level[topic] + score) / 2
    else:
        skill_level[topic] = score
    
    result = supabase.table("user_profiles") \
        .update({"skill_level": skill_level}) \
        .eq("user_id", user_id) \
        .execute()
    return result.data[0] if result.data else None


async def increment_watch_stats(profile_id: str, watch_duration: int, completed: bool = False):
    """Increment user's watch time and optionally videos completed"""
    profile = await get_user_profile_by_id(profile_id)
    if not profile:
        return None
    
    update_data = {
        "total_watch_time": profile["total_watch_time"] + watch_duration
    }
    if completed:
        update_data["videos_completed"] = profile["videos_completed"] + 1
    
    result = supabase.table("user_profiles") \
        .update(update_data) \
        .eq("id", profile_id) \
        .execute()
    return result.data[0] if result.data else None
