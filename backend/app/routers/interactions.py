from fastapi import APIRouter, Depends, HTTPException, status
from app.core.security import get_current_user
from app.models.interaction import InteractionCreate, WatchHistoryCreate, UserSkillsUpsert
from app.db.crud_interactions import record_interaction, record_watch_history, upsert_user_skills
from app.db.crud_users import get_user_profile_by_id
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

async def get_profile_id(user_id: str) -> str:
    """Convert auth user_id to profile ID"""
    profile = await get_user_profile_by_id(user_id)
    if not profile:
        raise HTTPException(status_code=404, detail="User profile not found")
    # Get the profile's actual ID from database
    from app.core.database import supabase
    response = supabase.table("user_profiles").select("id").eq("user_id", user_id).single().execute()
    if response.data:
        return response.data['id']
    raise HTTPException(status_code=404, detail="User profile ID not found")


@router.post("/record")
async def record_interaction_endpoint(
    payload: InteractionCreate,
    current_user: str = Depends(get_current_user),
):
    try:
        profile_id = await get_profile_id(current_user)
        success = await record_interaction(
            user_id=profile_id,
            video_id=payload.video_id,
            interaction_type=payload.interaction_type,
        )
        if not success:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to record interaction",
            )
        return {"status": "ok"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error recording interaction: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/watch")
async def record_watch_history_endpoint(
    payload: WatchHistoryCreate,
    current_user: str = Depends(get_current_user),
):
    try:
        profile_id = await get_profile_id(current_user)
        success = await record_watch_history(
            user_id=profile_id,
            video_id=payload.video_id,
            watch_duration=payload.watch_duration,
            completion_percentage=payload.completion_percentage,
        )
        if not success:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to record watch history",
            )
        return {"status": "ok"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error recording watch history: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/skills")
async def upsert_user_skills_endpoint(
    payload: UserSkillsUpsert,
    current_user: str = Depends(get_current_user),
):
    try:
        profile_id = await get_profile_id(current_user)
        success = await upsert_user_skills(profile_id, payload.skills)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to upsert user skills",
            )
        return {"status": "ok"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error upserting skills: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/watched")
async def get_watched_videos(
    current_user: str = Depends(get_current_user),
):
    """Get list of videos watched by the user"""
    try:
        profile_id = await get_profile_id(current_user)
        from app.core.database import supabase
        
        # Get watch history with video details
        response = supabase.table("watch_history")\
            .select("video_id, watch_duration, completion_percentage, created_at")\
            .eq("user_id", profile_id)\
            .order("created_at", desc=True)\
            .execute()
        
        watched = response.data or []
        
        # Enrich with video details
        result = []
        for watch in watched:
            video_response = supabase.table("videos")\
                .select("id, title, category, topic")\
                .eq("id", watch["video_id"])\
                .single()\
                .execute()
            
            if video_response.data:
                result.append({
                    **watch,
                    "title": video_response.data.get("title", "Unknown"),
                    "category": video_response.data.get("category", "Unknown"),
                    "topic": video_response.data.get("topic", "Unknown"),
                })
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching watched videos: {e}")
        raise HTTPException(status_code=500, detail=str(e))