from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.models.user import UserCreate, UserLogin, Token, UserProfile, UserProfileUpdate
from app.services.auth_service import signup_user, login_user, get_current_user_from_token
from app.core.security import get_current_user as get_current_user_from_jwt
from app.db.crud_users import get_user_profile_by_id, update_user_profile
from datetime import datetime, timezone
import logging

router = APIRouter()
logger = logging.getLogger(__name__)
security = HTTPBearer()

@router.post("/signup", response_model=Token, status_code=status.HTTP_201_CREATED)
async def signup(user_data: UserCreate):
    """Register a new user"""
    try:
        access_token, error = await signup_user(user_data)
        
        if error:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error
            )
        
        # Get user_id from token (decode it)
        from app.core.security import decode_token
        payload = decode_token(access_token)
        user_id = payload.get("sub") if payload else None
        
        return Token(
            access_token=access_token,
            token_type="bearer",
            user_id=user_id
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Signup endpoint error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )

@router.post("/login", response_model=Token)
async def login(login_data: UserLogin):
    """Login user and return JWT token"""
    try:
        access_token, error = await login_user(login_data.email, login_data.password)
        
        if error:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=error
            )
        
        # Get user_id from token
        from app.core.security import decode_token
        payload = decode_token(access_token)
        user_id = payload.get("sub") if payload else None
        
        return Token(
            access_token=access_token,
            token_type="bearer",
            user_id=user_id
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login endpoint error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )

@router.post("/logout")
async def logout(current_user: str = Depends(get_current_user_from_jwt)):
    """Logout user"""
    try:
        # JWT tokens are stateless, so logout is client-side
        # Just return success, client should delete token
        return {"message": "Logged out successfully"}
    except Exception as e:
        logger.error(f"Logout error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )

@router.get("/me", response_model=UserProfile)
async def get_me(current_user: str = Depends(get_current_user_from_jwt)):
    """Get current user's profile"""
    try:
        profile = await get_user_profile_by_id(current_user)
        if not profile:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User profile not found"
            )
        return profile
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get me error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )

@router.patch("/profile", response_model=UserProfile)
async def update_profile(
    payload: UserProfileUpdate,
    current_user: str = Depends(get_current_user_from_jwt),
):
    """Update current user's profile"""
    try:
        update_data = payload.model_dump(exclude_unset=True)
        if not update_data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No profile fields provided"
            )

        update_data["updated_at"] = datetime.now(timezone.utc).isoformat()
        await update_user_profile(current_user, update_data)

        profile = await get_user_profile_by_id(current_user)
        if not profile:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User profile not found"
            )
        return profile
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Update profile error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )

@router.post("/refresh")
async def refresh_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Refresh JWT token"""
    try:
        old_token = credentials.credentials
        
        # Get user from old token
        profile = await get_current_user_from_token(old_token)
        if not profile:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token"
            )
        
        # Create new token
        from app.core.security import create_access_token
        new_token = create_access_token(data={"sub": profile.user_id})
        
        return Token(
            access_token=new_token,
            token_type="bearer",
            user_id=profile.user_id
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Refresh token error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )