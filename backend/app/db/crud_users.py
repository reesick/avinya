from app.core.database import supabase
from app.models.user import UserProfile
from typing import Optional, List
from datetime import datetime, timezone
import logging

logger = logging.getLogger(__name__)

async def create_user_profile(
    user_id: str,
    email: str,
    full_name: Optional[str] = None,
    interests: List[str] = [],
    goals: Optional[str] = None,
    preferred_duration: Optional[str] = None
) -> bool:
    """Create a new user profile"""
    try:
        now = datetime.now(timezone.utc).isoformat()
        data = {
            "user_id": user_id,
            "email": email,
            "full_name": full_name,
            "interests": interests,
            "goals": goals,
            "preferred_duration": preferred_duration,
            "created_at": now,
            "updated_at": now,
            "skill_level": "beginner",  # Changed from {} to string
            "total_watch_time": 0,
            "videos_completed": 0
        }
        
        response = supabase.table("user_profiles").insert(data).execute()
        
        if response.data:
            logger.info(f"Created user profile for {email}")
            return True
        return False
        
    except Exception as e:
        logger.error(f"Error creating user profile: {e}")
        raise

async def get_user_profile_by_id(user_id: str) -> Optional[UserProfile]:
    """Get user profile by user ID"""
    try:
        response = supabase.table("user_profiles")\
            .select("*")\
            .eq("user_id", user_id)\
            .single()\
            .execute()
        
        if response.data:
            return UserProfile(**response.data)
        return None
        
    except Exception as e:
        logger.error(f"Error getting user profile: {e}")
        return None

async def get_user_profile_by_email(email: str) -> Optional[UserProfile]:
    """Get user profile by email"""
    try:
        response = supabase.table("user_profiles")\
            .select("*")\
            .eq("email", email)\
            .single()\
            .execute()
        
        if response.data:
            return UserProfile(**response.data)
        return None
        
    except Exception as e:
        logger.error(f"Error getting user profile by email: {e}")
        return None

async def update_user_profile(user_id: str, update_data: dict) -> bool:
    """Update user profile"""
    try:
        response = supabase.table("user_profiles")\
            .update(update_data)\
            .eq("user_id", user_id)\
            .execute()
        
        return bool(response.data)
        
    except Exception as e:
        logger.error(f"Error updating user profile: {e}")
        raise

async def update_user_skill_level(user_id: str, topic: str, score: float):
    """Update user's skill level for a specific topic"""
    try:
        # For now, just update the skill_level field with the topic
        # In the future, could implement topic-specific scores
        await update_user_profile(user_id, {"skill_level": topic})
        return True
        
    except Exception as e:
        logger.error(f"Error updating skill level: {e}")
        return False