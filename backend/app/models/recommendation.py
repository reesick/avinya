"""
EduTube Recommendation Models
Section 7.2 from EDUTUBE_PROJECT_DOCUMENTATION.md
"""
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class RecommendedVideo(BaseModel):
    """Single recommended video with score and reason"""
    video_id: str
    title: str
    score: float  # 0.0 to 1.0 (hybrid score)
    reason: str  # "Weak topic improvement" or "Similar users watched"
    thumbnail_url: Optional[str] = None
    category: Optional[str] = None
    duration: Optional[int] = None


class RecommendationResponse(BaseModel):
    """
    Response model for recommendations
    GET /recommend/{user_id} - Section 5.5
    """
    user_id: str
    recommended_videos: List[RecommendedVideo]
    generated_at: datetime
    cache_expires: datetime


class MLRecommendationRequest(BaseModel):
    """Request to ML engine for recommendations"""
    user_id: str
    user_profile: dict
    interactions: List[dict]
    limit: int = 10


class MLRecommendationResponse(BaseModel):
    """Response from ML engine"""
    video_ids: List[str]
    scores: List[float]
    reasons: List[str]
