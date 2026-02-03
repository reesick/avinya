from typing import List
import logging
from app.core.database import supabase

logger = logging.getLogger(__name__)


async def record_interaction(user_id: str, video_id: str, interaction_type: str) -> bool:
    try:
        supabase.table("interactions").upsert(
            {
                "user_id": user_id,
                "video_id": video_id,
                "interaction_type": interaction_type,
            },
            on_conflict="user_id,video_id,interaction_type"
        ).execute()
        return True
    except Exception as e:
        logger.error(f"Error recording interaction: {e}")
        return False


async def record_watch_history(
    user_id: str,
    video_id: str,
    watch_duration: int,
    completion_percentage: int,
) -> bool:
    try:
        supabase.table("watch_history").insert({
            "user_id": user_id,
            "video_id": video_id,
            "watch_duration": watch_duration,
            "completion_percentage": completion_percentage,
        }).execute()
        return True
    except Exception as e:
        logger.error(f"Error recording watch history: {e}")
        return False


async def upsert_user_skills(user_id: str, skills: List[str], proficiency: float = 0.6) -> bool:
    try:
        payload = [
            {
                "user_id": user_id,
                "skill_name": skill,
                "proficiency_level": proficiency,
            }
            for skill in skills
        ]
        if not payload:
            return True

        supabase.table("user_skills").upsert(payload).execute()
        return True
    except Exception as e:
        logger.error(f"Error upserting user skills: {e}")
        return False