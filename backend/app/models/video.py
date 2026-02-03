from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from enum import Enum

class Difficulty(str, Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"

# Base model with common fields
class VideoBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    category: str = Field(..., min_length=1, max_length=50)
    tags: List[str] = []
    duration: int = Field(default=0, ge=0, description="Duration in seconds")
    difficulty: Difficulty = Difficulty.BEGINNER

# For creating new videos
class VideoCreate(VideoBase):
    video_url: Optional[str] = None
    youtube_url: Optional[str] = None
    youtube_id: Optional[str] = None
    thumbnail_url: Optional[str] = None
    topic: Optional[str] = None
    source: str = "local"  # "local" or "youtube"

# For updating existing videos
class VideoUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    category: Optional[str] = Field(None, min_length=1, max_length=50)
    tags: Optional[List[str]] = None
    difficulty: Optional[Difficulty] = None

# Response model
class VideoResponse(VideoBase):
    id: str
    creator: Optional[str] = None
    video_url: Optional[str] = None
    youtube_url: Optional[str] = None
    youtube_id: Optional[str] = None
    thumbnail_url: Optional[str] = None
    topic: Optional[str] = None
    source: str = "local"  # "local" or "youtube"
    views: int = 0
    avg_completion_rate: float = 0.0
    avg_quiz_score: float = 0.0
    upload_date: Optional[datetime] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

# For upload form data
class VideoUploadRequest(BaseModel):
    title: str
    description: Optional[str] = None
    category: str
    tags: List[str] = []
    difficulty: Difficulty = Difficulty.BEGINNER

# For video listing with pagination
class VideoList(BaseModel):
    videos: List[VideoResponse]
    total: int
    page: int
    limit: int