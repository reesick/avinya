from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from enum import Enum

class LearningStyle(str, Enum):
    VISUAL = "visual"
    AUDITORY = "auditory"
    READING = "reading"
    KINESTHETIC = "kinesthetic"

class User(BaseModel):
    """User model matching your Supabase schema"""
    id: str
    email: str
    name: str
    avatar_url: Optional[str] = None
    
    # Learning profile
    interests: List[str] = Field(default_factory=list)
    learning_style: LearningStyle = LearningStyle.VISUAL
    skill_level: float = Field(ge=0, le=100, default=50.0)
    weekly_goal_hours: int = Field(ge=1, le=40, default=10)
    
    # Current state
    current_learning_path: List[str] = Field(default_factory=list)
    confidence_level: float = Field(ge=0, le=100, default=50.0)
    
    created_at: datetime
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "user_001",
                "email": "john@example.com",
                "name": "John Doe",
                "interests": ["python", "web-development"],
                "learning_style": "visual",
                "skill_level": 65.0,
                "weekly_goal_hours": 10,
                "current_learning_path": ["python-basics", "functions"],
                "confidence_level": 70.0,
                "created_at": "2024-01-01T00:00:00Z"
            }
        }