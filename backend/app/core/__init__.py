"""
EduTube Core Module
"""
from app.core.config import settings
from app.core.database import supabase, get_supabase_client
from app.core.security import (
    decode_supabase_token,
    get_current_user,
    get_current_user_optional,
    get_user_email_from_token
)
