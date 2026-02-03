from app.core.database import supabase
from app.core.config import settings
from supabase import create_client
from app.core.security import create_access_token, verify_password, get_password_hash
from app.db.crud_users import create_user_profile, get_user_profile_by_email
from app.models.user import UserCreate, UserProfile
import logging
from typing import Optional, Tuple

logger = logging.getLogger(__name__)


def get_auth_client():
    """Use anon key for auth operations to avoid service role auth issues."""
    anon_key = settings.SUPABASE_ANON_KEY or settings.SUPABASE_KEY
    return create_client(settings.SUPABASE_URL, anon_key)

async def signup_user(user_data: UserCreate) -> Tuple[Optional[str], Optional[str]]:
    """Register a new user with Supabase Auth"""
    try:
        logger.info(f"Attempting signup for: {user_data.email}")
        
        # Check if user already exists
        existing_profile = await get_user_profile_by_email(user_data.email)
        if existing_profile:
            logger.warning(f"Email already registered: {user_data.email}")
            return None, "Email already registered"

        logger.info(f"Creating Supabase Auth user: {user_data.email}")
        
        # Create user in Supabase Auth
        auth_client = get_auth_client()
        auth_response = auth_client.auth.sign_up({
            "email": user_data.email,
            "password": user_data.password
        })

        logger.info(f"Supabase response: {auth_response}")
        
        if not auth_response.user:
            logger.error(f"No user in auth response: {auth_response}")
            return None, "Failed to create user"

        user_id = auth_response.user.id
        logger.info(f"Auth user created: {user_id}")

        # Create user profile in our database
        logger.info(f"Creating user profile for: {user_id}")
        profile_created = await create_user_profile(
            user_id=user_id,
            email=user_data.email,
            full_name=user_data.full_name,
            interests=user_data.interests,
            goals=user_data.goals,
            preferred_duration=user_data.preferred_duration
        )
        
        if not profile_created:
            logger.error(f"Failed to create user profile for: {user_id}")
            return None, "Failed to create user profile"

        # Create JWT token
        access_token = create_access_token(data={"sub": user_id})
        logger.info(f"Signup successful for: {user_data.email}")

        return access_token, None

    except Exception as e:
        logger.error(f"Signup error for {user_data.email}: {e}", exc_info=True)
        return None, str(e)
async def login_user(email: str, password: str) -> Tuple[Optional[str], Optional[str]]:
    """Login user with Supabase Auth"""
    try:
        # Authenticate with Supabase using anon key
        auth_client = get_auth_client()
        auth_response = auth_client.auth.sign_in_with_password({
            "email": email,
            "password": password
        })
        
        if not auth_response.user:
            return None, "Invalid credentials"
        
        user_id = auth_response.user.id
        
        # Create JWT token
        access_token = create_access_token(data={"sub": user_id})
        
        return access_token, None
        
    except Exception as e:
        error_message = str(e)
        logger.error(f"Login error: {error_message}", exc_info=True)
        if "Email not confirmed" in error_message:
            return None, "Email not confirmed. Please verify your email."
        return None, "Invalid credentials"

async def get_current_user_from_token(token: str) -> Optional[UserProfile]:
    """Get user profile from JWT token"""
    try:
        # Decode token to get user_id
        from app.core.security import decode_token
        payload = decode_token(token)
        if not payload:
            return None
        
        user_id = payload.get("sub")
        if not user_id:
            return None
        
        # Get user profile from database
        from app.db.crud_users import get_user_profile_by_id
        profile = await get_user_profile_by_id(user_id)
        return profile
        
    except Exception as e:
        logger.error(f"Get user from token error: {e}")
        return None

async def logout_user(token: str) -> bool:
    """Logout user (invalidate token on client side)"""
    # With JWT, logout is client-side (token deletion)
    # We can't invalidate JWT server-side without a blacklist
    # For Supabase, we can sign out of the session
    try:
        supabase.auth.sign_out()
        return True
    except Exception as e:
        logger.error(f"Logout error: {e}")
        return False