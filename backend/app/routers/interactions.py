"""
EduTube Interactions Router
Section 5.3 from EDUTUBE_PROJECT_DOCUMENTATION.md
"""
from fastapi import APIRouter, HTTPException, status, Depends
from app.models.interaction import WatchInteraction, LikeInteraction, InteractionResponse
from app.core.security import get_current_user
from app.db.crud_interactions import log_watch_interaction, update_interaction_like, get_interaction
from app.db.crud_users import get_user_profile, increment_watch_stats
from app.db.crud_videos import increment_video_views

router = APIRouter()


@router.post("/watch", response_model=InteractionResponse)
async def track_watch(
    interaction: WatchInteraction,
    current_user: str = Depends(get_current_user)
):
    """
    POST /interactions/watch
    Section 5.3 - Log Watch Time
    """
    # Get user profile id
    profile = await get_user_profile(interaction.user_id)
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User profile not found"
        )
    
    # Log interaction
    interaction_data = {
        "user_id": profile["id"],
        "video_id": interaction.video_id,
        "watch_duration": interaction.watch_duration,
        "completion_percentage": interaction.completion_percentage
    }
    
    result = await log_watch_interaction(interaction_data)
    
    if not result:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to log interaction"
        )
    
    # Update user stats
    completed = interaction.completion_percentage >= 0.9
    await increment_watch_stats(profile["id"], interaction.watch_duration, completed)
    
    return InteractionResponse(
        interaction_id=result["id"],
        message="Watch time logged successfully"
    )


@router.post("/like", response_model=InteractionResponse)
async def like_video(
    interaction: LikeInteraction,
    current_user: str = Depends(get_current_user)
):
    """
    POST /interactions/like
    Section 5.3 - Like/Unlike Video
    """
    # Get user profile id
    profile = await get_user_profile(interaction.user_id)
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User profile not found"
        )
    
    # Check if interaction exists
    existing = await get_interaction(profile["id"], interaction.video_id)
    
    if not existing:
        # Create minimal interaction first
        await log_watch_interaction({
            "user_id": profile["id"],
            "video_id": interaction.video_id,
            "watch_duration": 0,
            "completion_percentage": 0
        })
    
    # Update like status
    result = await update_interaction_like(profile["id"], interaction.video_id, interaction.liked)
    
    message = "Video liked" if interaction.liked else "Video unliked"
    return InteractionResponse(
        interaction_id=result["id"] if result else "",
        message=message
    )
