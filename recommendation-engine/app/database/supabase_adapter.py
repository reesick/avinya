import os
from supabase import create_client, Client
from typing import List, Dict, Any
import logging
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

class SupabaseAdapter:
    def __init__(self):
        load_dotenv()
        self.url = os.getenv("SUPABASE_URL")
        self.key = os.getenv("SUPABASE_SERVICE_KEY")
        
        if not self.url or not self.key:
            raise ValueError("SUPABASE_URL and SUPABASE_SERVICE_KEY must be set")
        
        self.client: Client = create_client(self.url, self.key)
        logger.info("Connected to Supabase")

    def _resolve_profile_id(self, user_id: str) -> str | None:
        """Resolve auth user_id to user_profiles.id"""
        try:
            response = self.client.table("user_profiles").select("id").eq("user_id", user_id).single().execute()
            if response.data and response.data.get("id"):
                return response.data.get("id")
            return None
        except Exception as e:
            logger.error(f"Error resolving profile id: {e}")
            return None
    
    def get_user_interactions(self, user_id: str) -> List[Dict[str, Any]]:
        """Get all interactions for a user"""
        try:
            response = self.client.table("interactions").select("*").eq("user_id", user_id).execute()
            if response.data:
                return response.data

            profile_id = self._resolve_profile_id(user_id)
            if profile_id:
                response = self.client.table("interactions").select("*").eq("user_id", profile_id).execute()
                return response.data or []

            return []
        except Exception as e:
            logger.error(f"Error fetching interactions: {e}")
            return []
    
    def get_user_watch_history(self, user_id: str) -> List[Dict[str, Any]]:
        """Get watch history for a user"""
        try:
            response = self.client.table("watch_history").select("*").eq("user_id", user_id).execute()
            if response.data:
                return response.data

            profile_id = self._resolve_profile_id(user_id)
            if profile_id:
                response = self.client.table("watch_history").select("*").eq("user_id", profile_id).execute()
                return response.data or []

            return []
        except Exception as e:
            logger.error(f"Error fetching watch history: {e}")
            return []
    
    def get_user_skills(self, user_id: str) -> List[Dict[str, Any]]:
        """Get skills for a user"""
        try:
            response = self.client.table("user_skills").select("*").eq("user_id", user_id).execute()
            if response.data:
                return response.data

            profile_id = self._resolve_profile_id(user_id)
            if profile_id:
                response = self.client.table("user_skills").select("*").eq("user_id", profile_id).execute()
                return response.data or []

            return []
        except Exception as e:
            logger.error(f"Error fetching user skills: {e}")
            return []

    def get_user_profile(self, user_id: str) -> Dict[str, Any]:
        """Get user profile from user_profiles"""
        try:
            response = self.client.table("user_profiles").select("*").eq("user_id", user_id).single().execute()
            return response.data or {}
        except Exception as e:
            logger.error(f"Error fetching user profile: {e}")
            return {}
    
    def get_all_interactions(self) -> List[Dict[str, Any]]:
        """Get all interactions for collaborative filtering"""
        try:
            response = self.client.table("interactions").select("*").execute()
            return response.data or []
        except Exception as e:
            logger.error(f"Error fetching all interactions: {e}")
            return []
    
    def get_all_videos(self) -> List[Dict[str, Any]]:
        """Get all videos for content-based filtering"""
        try:
            response = self.client.table("videos").select("*").execute()
            return response.data or []
        except Exception as e:
            logger.error(f"Error fetching all videos: {e}")
            return []
    
    def get_all_watch_history(self) -> List[Dict[str, Any]]:
        """Get all watch history"""
        try:
            response = self.client.table("watch_history").select("*").execute()
            return response.data or []
        except Exception as e:
            logger.error(f"Error fetching all watch history: {e}")
            return []
    
    def get_all_user_skills(self) -> List[Dict[str, Any]]:
        """Get all user skills"""
        try:
            response = self.client.table("user_skills").select("*").execute()
            return response.data or []
        except Exception as e:
            logger.error(f"Error fetching all user skills: {e}")
            return []
    
    def record_interaction(self, user_id: str, video_id: str, interaction_type: str) -> bool:
        """Record a user interaction"""
        try:
            self.client.table("interactions").upsert({
                "user_id": user_id,
                "video_id": video_id,
                "interaction_type": interaction_type
            }).execute()
            return True
        except Exception as e:
            logger.error(f"Error recording interaction: {e}")
            return False
    
    def record_watch(self, user_id: str, video_id: str, watch_duration: int = 0, completion_percentage: int = 0) -> bool:
        """Record a watch history entry"""
        try:
            self.client.table("watch_history").insert({
                "user_id": user_id,
                "video_id": video_id,
                "watch_duration": watch_duration,
                "completion_percentage": completion_percentage
            }).execute()
            return True
        except Exception as e:
            logger.error(f"Error recording watch: {e}")
            return False
    
    def get_videos_by_topic(self, topic: str) -> List[Dict[str, Any]]:
        """Get videos by topic for content-based filtering"""
        try:
            response = self.client.table("videos").select("*").ilike("topic", f"%{topic}%").execute()
            return response.data or []
        except Exception as e:
            logger.error(f"Error fetching videos by topic: {e}")
            return []
