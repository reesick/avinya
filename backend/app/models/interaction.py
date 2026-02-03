from datetime import datetime
from typing import Optional, Literal
from pydantic import BaseModel, Field

InteractionType = Literal["view", "like", "dislike", "bookmark", "complete"]


class InteractionCreate(BaseModel):
	video_id: str
	interaction_type: InteractionType


class WatchHistoryCreate(BaseModel):
	video_id: str
	watch_duration: int = Field(ge=0, description="Seconds watched")
	completion_percentage: int = Field(ge=0, le=100, description="Completion 0-100")


class UserSkillsUpsert(BaseModel):
	skills: list[str]


class InteractionResponse(BaseModel):
	id: Optional[str] = None
	user_id: str
	video_id: str
	interaction_type: InteractionType
	timestamp: Optional[datetime] = None


class WatchHistoryResponse(BaseModel):
	id: Optional[str] = None
	user_id: str
	video_id: str
	watch_duration: int
	completion_percentage: int
	watched_at: Optional[datetime] = None
