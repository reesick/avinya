from typing import List, Optional
from pydantic import BaseModel


class RecommendationVideo(BaseModel):
	id: str
	title: str
	thumbnail_url: Optional[str] = None
	video_url: Optional[str] = None
	duration: Optional[int] = None
	category: Optional[str] = None
	difficulty: Optional[str] = None


class RecommendationItem(BaseModel):
	video: RecommendationVideo
	score: float
	reason: str
	strategy: str
	explanation: str


class RecommendationResponse(BaseModel):
	user_id: str
	recommendations: List[RecommendationItem]
	count: int
	strategies_used: List[str]
