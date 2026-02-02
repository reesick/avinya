"""
EduTube Database Connection
Section 7.5 from EDUTUBE_PROJECT_DOCUMENTATION.md
"""
from supabase import create_client, Client
from app.core.config import settings


def get_supabase_client() -> Client:
    """Get Supabase client using service role key for backend operations"""
    return create_client(
        settings.SUPABASE_URL,
        settings.SUPABASE_SERVICE_ROLE_KEY
    )


def get_supabase_anon_client() -> Client:
    """Get Supabase client using anon key for public operations"""
    return create_client(
        settings.SUPABASE_URL,
        settings.SUPABASE_ANON_KEY
    )


# Global client instance
supabase: Client = get_supabase_client()
