"""
EduTube Roadmap Models
Section 7.2 from EDUTUBE_PROJECT_DOCUMENTATION.md
"""
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class RoadmapOption(BaseModel):
    """
    Single roadmap option
    GET /roadmap/options - Section 5.6
    """
    roadmap_id: str
    title: str
    description: str
    total_videos: int
    estimated_hours: float
    difficulty: str


class RoadmapOptionsResponse(BaseModel):
    """Response for available roadmaps"""
    roadmaps: List[RoadmapOption]


class RoadmapSelect(BaseModel):
    """
    Request to select a roadmap
    POST /roadmap/select - Section 5.6
    """
    user_id: str
    roadmap_id: str


class RoadmapVideo(BaseModel):
    """Video in a roadmap with status"""
    video_id: str
    title: str
    status: str  # "completed", "in_progress", "not_started"
    quiz_score: Optional[float] = None


class UserRoadmapResponse(BaseModel):
    """
    Response for user's roadmap
    GET /roadmap/{user_id} - Section 5.6
    """
    user_roadmap_id: str
    roadmap_id: str
    title: str
    progress: int  # 0-100
    videos: List[RoadmapVideo]
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None


class RoadmapSelectResponse(BaseModel):
    """
    Response after selecting a roadmap
    POST /roadmap/select - Section 5.6
    """
    user_roadmap_id: str
    roadmap_id: str
    video_sequence: List[str]
    progress: int = 0
    started_at: datetime
