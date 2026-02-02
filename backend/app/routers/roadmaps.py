"""
EduTube Roadmaps Router
Section 5.6 from EDUTUBE_PROJECT_DOCUMENTATION.md
"""
from fastapi import APIRouter, HTTPException, status, Depends
from datetime import datetime
from app.models.roadmap import (
    RoadmapOptionsResponse, RoadmapOption, RoadmapSelect,
    RoadmapSelectResponse, UserRoadmapResponse, RoadmapVideo
)
from app.core.security import get_current_user
from app.db.crud_users import get_user_profile
from app.db.crud_videos import get_videos
from app.db.queries import get_roadmap_options, create_user_roadmap, get_user_roadmaps

router = APIRouter()


@router.get("/options", response_model=RoadmapOptionsResponse)
async def list_roadmap_options():
    """
    GET /roadmap/options
    Section 5.6 - Get Available Roadmaps
    """
    options = await get_roadmap_options()
    
    roadmaps = [
        RoadmapOption(
            roadmap_id=r["roadmap_id"],
            title=r["title"],
            description=r["description"],
            total_videos=r["total_videos"],
            estimated_hours=r["estimated_hours"],
            difficulty=r["difficulty"]
        )
        for r in options
    ]
    
    return RoadmapOptionsResponse(roadmaps=roadmaps)


@router.post("/select", response_model=RoadmapSelectResponse)
async def select_roadmap(
    selection: RoadmapSelect,
    current_user: str = Depends(get_current_user)
):
    """
    POST /roadmap/select
    Section 5.6 - Select a Roadmap
    """
    # Get user profile
    profile = await get_user_profile(selection.user_id)
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Get roadmap template
    options = await get_roadmap_options()
    roadmap_template = None
    for opt in options:
        if opt["roadmap_id"] == selection.roadmap_id:
            roadmap_template = opt
            break
    
    if not roadmap_template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Roadmap not found"
        )
    
    # Get videos for this roadmap (by category matching)
    # Map roadmap_id to category
    category_map = {
        "python-basics": "Programming",
        "web-development": "Web Development",
        "data-science": "Data Science"
    }
    category = category_map.get(selection.roadmap_id, "Programming")
    
    videos = await get_videos(category=category, limit=roadmap_template["total_videos"])
    video_sequence = [v["id"] for v in videos]
    
    # Create user roadmap
    roadmap_data = {
        "user_id": profile["id"],
        "roadmap_id": selection.roadmap_id,
        "title": roadmap_template["title"],
        "description": roadmap_template["description"],
        "video_sequence": video_sequence,
        "progress": 0
    }
    
    result = await create_user_roadmap(roadmap_data)
    
    if not result:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create roadmap"
        )
    
    return RoadmapSelectResponse(
        user_roadmap_id=result["id"],
        roadmap_id=selection.roadmap_id,
        video_sequence=video_sequence,
        progress=0,
        started_at=datetime.utcnow()
    )


@router.get("/{user_id}", response_model=UserRoadmapResponse)
async def get_user_roadmap(
    user_id: str,
    current_user: str = Depends(get_current_user)
):
    """
    GET /roadmap/{user_id}
    Section 5.6 - Get User's Active Roadmap
    """
    profile = await get_user_profile(user_id)
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    roadmaps = await get_user_roadmaps(profile["id"])
    
    if not roadmaps:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No active roadmap found"
        )
    
    # Get the most recent roadmap
    roadmap = roadmaps[0]
    
    # Get video details and status
    from app.db.crud_videos import get_videos_by_ids
    from app.db.crud_interactions import get_user_interactions
    
    videos = await get_videos_by_ids(roadmap["video_sequence"])
    interactions = await get_user_interactions(profile["id"])
    
    # Build interaction lookup
    interaction_lookup = {i["video_id"]: i for i in interactions}
    
    roadmap_videos = []
    for v in videos:
        interaction = interaction_lookup.get(v["id"])
        if interaction:
            if interaction.get("completion_percentage", 0) >= 0.9:
                status = "completed"
            else:
                status = "in_progress"
            quiz_score = interaction.get("quiz_score")
        else:
            status = "not_started"
            quiz_score = None
        
        roadmap_videos.append(RoadmapVideo(
            video_id=v["id"],
            title=v["title"],
            status=status,
            quiz_score=quiz_score
        ))
    
    return UserRoadmapResponse(
        user_roadmap_id=roadmap["id"],
        roadmap_id=roadmap["roadmap_id"],
        title=roadmap["title"],
        progress=roadmap["progress"],
        videos=roadmap_videos,
        started_at=roadmap.get("started_at"),
        completed_at=roadmap.get("completed_at")
    )
