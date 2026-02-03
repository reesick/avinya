from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from enum import Enum

class Difficulty(str, Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"

class Video(BaseModel):
    """Video model matching your Supabase schema"""
    id: str
    title: str
    description: str
    thumbnail_url: Optional[str] = None
    video_url: Optional[str] = None
    youtube_id: Optional[str] = None
    youtube_url: Optional[str] = None
    topic: Optional[str] = None
    source: str = "local"
    duration: int = Field(default=0, description="Duration in seconds")
    difficulty: Difficulty = Difficulty.BEGINNER
    category: str = "General"
    tags: List[str] = Field(default_factory=list)
    instructor: str = "Unknown Instructor"
    views: int = 0
    average_rating: float = Field(default=0.0, ge=0, le=5)
    
    # Learning metadata
    learning_objectives: List[str] = Field(default_factory=list)
    prerequisites: List[str] = Field(default_factory=list)
    concepts: List[str] = Field(default_factory=list)
    transcript: Optional[str] = None
    
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)