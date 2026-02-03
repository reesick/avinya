from fastapi import APIRouter, Depends, HTTPException
from app.core.security import get_current_user
from app.core.database import supabase
from app.models.chat import ChatRequest, ChatResponse
from app.services.chat_service import chat_service
from app.db.crud_users import get_user_profile_by_id
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


async def resolve_profile_id(user_id: str) -> str:
    response = supabase.table("user_profiles").select("id").eq("user_id", user_id).single().execute()
    if response.data:
        return response.data["id"]
    raise HTTPException(status_code=404, detail="User profile ID not found")


@router.post("", response_model=ChatResponse)
async def chat_with_user(
    payload: ChatRequest,
    current_user: str = Depends(get_current_user),
):
    try:
        profile = await get_user_profile_by_id(current_user)
        profile_id = await resolve_profile_id(current_user)

        skills_response = supabase.table("user_skills")\
            .select("skill_name, proficiency_level")\
            .eq("user_id", profile_id)\
            .execute()

        watch_response = supabase.table("watch_history")\
            .select("video_id, watch_duration, completion_percentage")\
            .eq("user_id", profile_id)\
            .order("created_at", desc=True)\
            .limit(5)\
            .execute()

        quiz_response = supabase.table("quiz_results")\
            .select("score, topic, difficulty, created_at")\
            .eq("user_id", profile_id)\
            .order("created_at", desc=True)\
            .limit(5)\
            .execute()

        context = {
            "profile": profile.model_dump() if profile else None,
            "skills": skills_response.data or [],
            "recent_watch_history": watch_response.data or [],
            "recent_quiz_results": quiz_response.data or [],
        }

        reply = await chat_service.generate_reply(payload.message, context)
        return ChatResponse(reply=reply)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Chat error: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate chat response")
