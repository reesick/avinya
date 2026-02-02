"""
EduTube Video Models
Section 7.2 from EDUTUBE_PROJECT_DOCUMENTATION.md
"""
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class VideoUpload(BaseModel):
    """
    Request model for video upload
    POST /videos/upload - Section 5.2
    """
    title: str
    description: str
    category: str
    difficulty: str  # beginner, intermediate, advanced
    tags: List[str]


class VideoCreate(BaseModel):
    """Create video with all fields"""
    title: str
    description: Optional[str] = None
    creator: Optional[str] = None
    category: str
    tags: List[str] = []
    duration: int
    difficulty: str
    video_url: str
    thumbnail_url: Optional[str] = None


class VideoResponse(BaseModel):
    """
    Response model for video list
    GET /videos - Section 5.2
    """
    video_id: str
    title: str
    creator: Optional[str] = None
    category: str
    duration: int
    views: int = 0
    thumbnail_url: Optional[str] = None
    difficulty: str


class VideoDetail(BaseModel):
    """
    Response model for single video
    GET /videos/{video_id} - Section 5.2
    """
    video_id: str
    title: str
    description: Optional[str] = None
    creator: Optional[str] = None
    category: str
    tags: List[str] = []
    duration: int
    video_url: str
    thumbnail_url: Optional[str] = None
    views: int = 0
    avg_completion_rate: float = 0.0
    avg_quiz_score: float = 0.0
    upload_date: Optional[datetime] = None


class VideoListResponse(BaseModel):
    """
    Response model for video list with pagination
    GET /videos - Section 5.2
    """
    videos: List[VideoResponse]
    total: int
