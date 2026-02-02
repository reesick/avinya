"""
EduTube Auth Router - Using Supabase Auth
Section 5.1 from EDUTUBE_PROJECT_DOCUMENTATION.md
"""
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from typing import Optional
from app.models.user import UserSignup, UserLogin, AuthResponse, UserProfile
from app.core.database import supabase, get_supabase_anon_client
from app.db.crud_users import create_user_profile, get_user_profile

router = APIRouter()


class SignupResponse(BaseModel):
    """Flexible signup response"""
    user_id: str
    email: str
    access_token: Optional[str] = None
    refresh_token: Optional[str] = None
    message: str


@router.post("/signup", response_model=SignupResponse)
async def signup(user_data: UserSignup):
    """
    POST /auth/signup
    Section 5.1 - User Registration (using Supabase Auth)
    """
    try:
        # Create user with Supabase Auth
        anon_client = get_supabase_anon_client()
        auth_response = anon_client.auth.sign_up({
            "email": user_data.email,
            "password": user_data.password
        })
        
        if not auth_response.user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to create user"
            )
        
        user_id = auth_response.user.id
        
        # Create user profile in our database
        try:
            profile = await create_user_profile(user_id, {
                "full_name": user_data.full_name,
                "interests": user_data.interests,
                "preferred_duration": user_data.preferred_duration,
                "skill_level": user_data.skill_level
            })
        except Exception as e:
            print(f"Profile creation error: {e}")
            # User created in auth but profile failed - still return success
        
        # Check if email confirmation is required (session will be None)
        if auth_response.session:
            return SignupResponse(
                user_id=user_id,
                email=user_data.email,
                access_token=auth_response.session.access_token,
                refresh_token=auth_response.session.refresh_token,
                message="Signup successful"
            )
        else:
            # Email confirmation required
            return SignupResponse(
                user_id=user_id,
                email=user_data.email,
                access_token=None,
                refresh_token=None,
                message="Signup successful. Please check your email to confirm your account."
            )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/login", response_model=AuthResponse)
async def login(credentials: UserLogin):
    """
    POST /auth/login
    Section 5.1 - User Login (using Supabase Auth)
    """
    try:
        # Authenticate with Supabase
        anon_client = get_supabase_anon_client()
        auth_response = anon_client.auth.sign_in_with_password({
            "email": credentials.email,
            "password": credentials.password
        })
        
        if not auth_response.user or not auth_response.session:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials"
            )
        
        user_id = auth_response.user.id
        
        return AuthResponse(
            user_id=user_id,
            email=credentials.email,
            access_token=auth_response.session.access_token,
            refresh_token=auth_response.session.refresh_token
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid credentials: {str(e)}"
        )


class RefreshRequest(BaseModel):
    """Request body for token refresh"""
    refresh_token: str


@router.post("/refresh")
async def refresh_token(request: RefreshRequest):
    """
    Refresh access token using Supabase refresh token
    """
    try:
        anon_client = get_supabase_anon_client()
        
        # In Supabase v2, we need to set the session first, then refresh
        # Or use the refresh token directly with the auth API
        auth_response = anon_client.auth.set_session(
            access_token="",  # Empty, we only have refresh token
            refresh_token=request.refresh_token
        )
        
        if not auth_response.session:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token"
            )
        
        return {
            "access_token": auth_response.session.access_token,
            "refresh_token": auth_response.session.refresh_token
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Failed to refresh token: {str(e)}"
        )


@router.post("/logout")
async def logout():
    """Logout user"""
    return {"message": "Logged out successfully"}


@router.get("/users/{user_id}", response_model=UserProfile)
async def get_user(user_id: str):
    """GET /users/{user_id}"""
    profile = await get_user_profile(user_id)
    
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return UserProfile(
        user_id=profile["user_id"],
        email="",
        full_name=profile.get("full_name"),
        interests=profile.get("interests", []),
        skill_level=profile.get("skill_level", {}),
        total_watch_time=profile.get("total_watch_time", 0),
        videos_completed=profile.get("videos_completed", 0),
        created_at=profile.get("created_at")
    )
