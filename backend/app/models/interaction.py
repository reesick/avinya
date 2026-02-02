"""
EduTube Interaction Models
Section 7.2 from EDUTUBE_PROJECT_DOCUMENTATION.md
"""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class WatchInteraction(BaseModel):
    """
    Request model for watch interaction
    POST /interactions/watch - Section 5.3
    """
    user_id: str
    video_id: str
    watch_duration: int  # seconds actually watched
    completion_percentage: float  # 0.0 to 1.0


class LikeInteraction(BaseModel):
    """
    Request model for like interaction
    POST /interactions/like - Section 5.3
    """
    user_id: str
    video_id: str
    liked: bool


class InteractionResponse(BaseModel):
    """Response for interaction operations"""
    interaction_id: str
    message: str


class InteractionRecord(BaseModel):
    """Full interaction record from database"""
    id: str
    user_id: str
    video_id: str
    watch_duration: int
    completion_percentage: float
    quiz_score: Optional[float] = None
    engagement_score: Optional[float] = None
    liked: bool = False
    watched_at: Optional[datetime] = None
