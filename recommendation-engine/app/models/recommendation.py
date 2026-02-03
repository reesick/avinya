from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from app.models.video import Video

class Recommendation(BaseModel):
    """Recommendation model"""
    video: Video
    score: float = Field(ge=0, le=1, description="Recommendation score 0-1")
    reason: str = Field(description="Short reason for recommendation")
    strategy: str = Field(description="Algorithm used: content, collaborative, knowledge, hybrid")
    explanation: str = Field(description="Detailed explanation")
    
    class Config:
        json_schema_extra = {
            "example": {
                "video": {
                    "id": "vid_001",
                    "title": "Python Functions Explained",
                    "description": "Learn how to write and use functions in Python",
                    "thumbnail_url": "https://example.com/thumb.jpg"
                },
                "score": 0.85,
                "reason": "Matches your interests in Python",
                "strategy": "content",
                "explanation": "This video covers concepts you're currently learning and matches your visual learning style"
            }
        }