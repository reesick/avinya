from supabase import create_client, Client
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

class SupabaseClient:
    _instance: Client = None
    
    @classmethod
    def get_client(cls) -> Client:
        if cls._instance is None:
            try:
                # For backend operations, use service_role key
                # For auth operations in frontend, use anon key
                supabase_key = settings.SUPABASE_SERVICE_KEY or settings.SUPABASE_KEY
                cls._instance = create_client(
                    settings.SUPABASE_URL,
                    supabase_key  # service_role key for admin operations
                )
                logger.info("Supabase client initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize Supabase client: {e}")
                raise
        return cls._instance

# Global supabase instance for backend
supabase = SupabaseClient.get_client()