"""
EduTube Progress Router
Section 5.7 from EDUTUBE_PROJECT_DOCUMENTATION.md
"""
from fastapi import APIRouter, HTTPException, status, Depends
from typing import List, Dict
from pydantic import BaseModel
from datetime import datetime
from app.core.security import get_current_user
from app.db.crud_users import get_user_profile
from app.db.crud_interactions import get_user_interactions
from app.db.queries import get_user_quiz_results, get_user_roadmaps, get_user_weak_topics
from app.db.crud_videos import get_videos_by_ids

router = APIRouter()


class RecentActivity(BaseModel):
    video_id: str
    title: str
    watched_at: datetime


class ProgressResponse(BaseModel):
    """
    Response for user progress
    GET /progress/{user_id} - Section 5.7
    """
    user_id: str
    total_videos_watched: int
    total_watch_time: int
    avg_completion_rate: float
    avg_quiz_score: float
    weak_topics: List[str]
    strong_topics: List[str]
    roadmap_progress: Dict[str, int]
    recent_activity: List[RecentActivity]


@router.get("/{user_id}", response_model=ProgressResponse)
async def get_progress(
    user_id: str,
    current_user: str = Depends(get_current_user)
):
    """
    GET /progress/{user_id}
    Section 5.7 - Get User Progress Dashboard
    """
    profile = await get_user_profile(user_id)
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Get interactions
    interactions = await get_user_interactions(profile["id"])
    
    # Calculate stats
    total_videos = len(interactions)
    total_watch_time = sum(i.get("watch_duration", 0) for i in interactions)
    
    completion_rates = [i.get("completion_percentage", 0) for i in interactions if i.get("completion_percentage")]
    avg_completion = sum(completion_rates) / len(completion_rates) if completion_rates else 0
    
    quiz_scores = [i.get("quiz_score", 0) for i in interactions if i.get("quiz_score") is not None]
    avg_quiz = sum(quiz_scores) / len(quiz_scores) if quiz_scores else 0
    
    # Get weak and strong topics
    weak_topics = await get_user_weak_topics(profile["id"])
    
    # Determine strong topics from skill_level
    skill_level = profile.get("skill_level", {})
    strong_topics = [topic for topic, score in skill_level.items() if score >= 0.8]
    
    # Get roadmap progress
    roadmaps = await get_user_roadmaps(profile["id"])
    roadmap_progress = {r["roadmap_id"]: r["progress"] for r in roadmaps}
    
    # Get recent activity
    recent_video_ids = [i["video_id"] for i in interactions[:5]]
    recent_videos = await get_videos_by_ids(recent_video_ids) if recent_video_ids else []
    video_lookup = {v["id"]: v for v in recent_videos}
    
    recent_activity = []
    for i in interactions[:5]:
        video = video_lookup.get(i["video_id"])
        if video:
            recent_activity.append(RecentActivity(
                video_id=i["video_id"],
                title=video["title"],
                watched_at=i.get("watched_at", datetime.utcnow())
            ))
    
    return ProgressResponse(
        user_id=user_id,
        total_videos_watched=total_videos,
        total_watch_time=total_watch_time,
        avg_completion_rate=round(avg_completion, 2),
        avg_quiz_score=round(avg_quiz, 2),
        weak_topics=weak_topics,
        strong_topics=strong_topics,
        roadmap_progress=roadmap_progress,
        recent_activity=recent_activity
    )
