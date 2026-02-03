from pydantic import BaseModel, EmailStr, field_validator
from typing import List, Optional, Dict, Union
from datetime import datetime
import json

class UserBase(BaseModel):
    email: EmailStr
    full_name: Optional[str] = None

class UserCreate(UserBase):
    password: str
    interests: List[str] = []
    goals: Optional[str] = None
    preferred_duration: Optional[str] = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserProfile(BaseModel):
    user_id: str
    email: EmailStr
    full_name: Optional[str] = None
    interests: List[str] = []
    goals: Optional[List[str]] = []
    skill_level: Optional[str] = None  # Changed from Dict to str
    preferred_duration: Optional[str] = None
    total_watch_time: int = 0
    videos_completed: int = 0
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    @field_validator('interests', 'goals', mode='before')
    @classmethod
    def parse_json_fields(cls, v):
        """Parse JSON string fields to lists"""
        if isinstance(v, str):
            try:
                return json.loads(v)
            except (json.JSONDecodeError, ValueError):
                return []
        return v if v is not None else []

class UserProfileUpdate(BaseModel):
    full_name: Optional[str] = None
    interests: Optional[List[str]] = None
    goals: Optional[List[str]] = None
    skill_level: Optional[str] = None
    preferred_duration: Optional[str] = None

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str