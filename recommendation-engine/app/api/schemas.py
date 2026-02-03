from pydantic import BaseModel
from typing import List, Optional
from app.models.recommendation import Recommendation

class RecommendationResponse(BaseModel):
    """Response model for recommendations"""
    user_id: str
    recommendations: List[Recommendation]
    count: int
    strategies_used: List[str]
    
    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "user_001",
                "recommendations": [],
                "count": 0,
                "strategies_used": ["content", "collaborative"]
            }
        }