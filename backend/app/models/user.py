"""
EduTube User Models
Section 7.2 from EDUTUBE_PROJECT_DOCUMENTATION.md
"""
from pydantic import BaseModel, EmailStr
from typing import List, Dict, Optional
from datetime import datetime


class UserSignup(BaseModel):
    """
    Request model for user signup
    POST /auth/signup - Section 5.1
    """
    email: EmailStr
    password: str
    full_name: str
    interests: List[str]
    preferred_duration: str  # "short", "medium", "long"
    skill_level: str = "beginner"


class UserLogin(BaseModel):
    """
    Request model for user login
    POST /auth/login - Section 5.1
    """
    email: EmailStr
    password: str


class UserProfile(BaseModel):
    """
    Response model for user profile
    GET /users/{user_id} - Section 5.1
    """
    user_id: str
    email: str
    full_name: Optional[str] = None
    interests: List[str] = []
    skill_level: Dict[str, float] = {}  # {"math": 0.7, "python": 0.4}
    total_watch_time: int = 0
    videos_completed: int = 0
    created_at: Optional[datetime] = None


class UserProfileUpdate(BaseModel):
    """Update user profile"""
    full_name: Optional[str] = None
    interests: Optional[List[str]] = None
    goals: Optional[str] = None
    preferred_duration: Optional[str] = None


class AuthResponse(BaseModel):
    """
    Response model for authentication
    Section 5.1 - auth responses
    """
    user_id: str
    email: str
    access_token: str
    refresh_token: str


class TokenData(BaseModel):
    """JWT token payload data"""
    sub: str  # user_id
    email: Optional[str] = None
    exp: Optional[datetime] = None
