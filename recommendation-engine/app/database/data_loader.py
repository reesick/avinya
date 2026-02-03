from typing import List, Dict, Any, Optional
from app.models.video import Video
from app.models.user import User
from app.database.dummy_data import DummyDataGenerator
from app.database.supabase_adapter import SupabaseAdapter
from app.config import settings
import logging

logger = logging.getLogger(__name__)

class DataLoader:
    """Loads data from dummy source or Supabase"""
    
    def __init__(self, source: str = None):
        self.source = source or settings.data_source
        self.dummy_generator = DummyDataGenerator()
        self.supabase_adapter = None
        self._videos_cache = None
        self._users_cache = None
        self._interactions_cache = None
        self._watch_history_cache = None
        self._user_skills_cache = None
        
        if self.source == "supabase":
            try:
                self.supabase_adapter = SupabaseAdapter()
                logger.info("Supabase adapter initialized")
            except Exception as e:
                logger.error(f"Failed to initialize Supabase adapter: {e}")
                raise
        
    async def get_all_videos(self) -> List[Video]:
        """Get all videos from current data source"""
        if self.source == "dummy":
            if self._videos_cache is None:
                self._videos_cache = self.dummy_generator.generate_videos(
                    settings.dummy_videos_count
                )
            return self._videos_cache
        elif self.source == "supabase":
            if self._videos_cache is None and self.supabase_adapter:
                try:
                    raw_videos = self.supabase_adapter.get_all_videos()
                    self._videos_cache = [self._convert_to_video(v) for v in raw_videos]
                except Exception as e:
                    logger.error(f"Error fetching videos from Supabase: {e}")
                    return []
            return self._videos_cache or []
        else:
            raise ValueError(f"Unknown data source: {self.source}")
    
    def _convert_to_video(self, data: Dict) -> Video:
        """Convert Supabase data to Video model"""
        raw_tags = data.get('tags') or []
        if not isinstance(raw_tags, list):
            raw_tags = []

        category = data.get('category', '')
        topic = data.get('topic') or ''

        # Enrich tags with category/topic for better matching
        enriched_tags = list(raw_tags)
        for tag in [category, topic]:
            if tag and tag not in enriched_tags:
                enriched_tags.append(tag)

        return Video(
            id=str(data.get('id')),
            title=data.get('title', ''),
            description=data.get('description', ''),
            category=category,
            tags=enriched_tags,
            duration=data.get('duration', 0),
            difficulty=data.get('difficulty', 'beginner'),
            youtube_id=data.get('youtube_id'),
            youtube_url=data.get('youtube_url'),
            topic=topic,
            source=data.get('source', 'local')
        )
    
    async def get_video_by_id(self, video_id: str) -> Optional[Video]:
        """Get video by ID"""
        videos = await self.get_all_videos()
        for video in videos:
            if video.id == video_id:
                return video
        return None
    
    async def get_all_users(self) -> List[User]:
        """Get all users from current data source"""
        if self.source == "dummy":
            if self._users_cache is None:
                self._users_cache = self.dummy_generator.generate_users(
                    settings.dummy_users_count
                )
            return self._users_cache
        elif self.source == "supabase":
            if self._users_cache is None:
                self._users_cache = []
            return self._users_cache
        else:
            raise ValueError(f"Unknown data source: {self.source}")
    
    async def get_user_by_id(self, user_id: str) -> Optional[User]:
        """Get user by ID"""
        if self.source == "supabase" and self.supabase_adapter:
            try:
                profile = self.supabase_adapter.get_user_profile(user_id)
                skills = self.supabase_adapter.get_user_skills(user_id)

                if not profile:
                    return None

                interests = []
                if profile.get("interests"):
                    interests.extend(profile.get("interests", []))
                if skills:
                    interests.extend([s.get("skill_name") for s in skills if s.get("skill_name")])

                interests = list({i for i in interests if i})

                return User(
                    id=str(profile.get("user_id")),
                    email=profile.get("email", ""),
                    name=profile.get("full_name") or "User",
                    interests=interests,
                    created_at=profile.get("created_at") or "2024-01-01T00:00:00Z",
                )
            except Exception as e:
                logger.error(f"Error building user from Supabase: {e}")
                return None

        users = await self.get_all_users()
        for user in users:
            if user.id == user_id:
                return user
        return None
    
    async def get_user_interactions(self, user_id: str) -> List[Dict[str, Any]]:
        """Get user's interactions"""
        if self.source == "dummy":
            # Return dummy interactions
            videos = await self.get_all_videos()
            return self.dummy_generator.generate_interactions(user_id, videos)
        elif self.source == "supabase":
            if self.supabase_adapter:
                try:
                    return self.supabase_adapter.get_user_interactions(user_id)
                except Exception as e:
                    logger.error(f"Error fetching interactions from Supabase: {e}")
                    return []
        return []
    
    async def get_user_watch_history(self, user_id: str) -> List[Dict[str, Any]]:
        """Get user's watch history"""
        if self.source == "dummy":
            videos = await self.get_all_videos()
            return self.dummy_generator.generate_watch_history(user_id, videos)
        elif self.source == "supabase":
            if self.supabase_adapter:
                try:
                    return self.supabase_adapter.get_user_watch_history(user_id)
                except Exception as e:
                    logger.error(f"Error fetching watch history from Supabase: {e}")
                    return []
        return []
    
    async def get_user_skills(self, user_id: str) -> List[Dict[str, Any]]:
        """Get user's skills"""
        if self.source == "supabase":
            if self.supabase_adapter:
                try:
                    return self.supabase_adapter.get_user_skills(user_id)
                except Exception as e:
                    logger.error(f"Error fetching user skills from Supabase: {e}")
                    return []
        return []
    
    async def get_all_interactions(self) -> List[Dict[str, Any]]:
        """Get all interactions for collaborative filtering"""
        if self.source == "supabase":
            if self.supabase_adapter:
                try:
                    return self.supabase_adapter.get_all_interactions()
                except Exception as e:
                    logger.error(f"Error fetching all interactions from Supabase: {e}")
                    return []
        return []
    
    async def search_videos(
        self, 
        query: str = None, 
        tags: List[str] = None,
        difficulty: str = None,
        category: str = None,
        limit: int = 20
    ) -> List[Video]:
        """Search videos with filters"""
        videos = await self.get_all_videos()
        results = videos
        
        if query:
            query_lower = query.lower()
            results = [
                v for v in results 
                if query_lower in v.title.lower() 
                or query_lower in v.description.lower()
            ]
        
        if tags:
            results = [
                v for v in results 
                if any(tag.lower() in [t.lower() for t in v.tags] for tag in tags)
            ]
        
        if difficulty:
            results = [v for v in results if v.difficulty.value == difficulty]
        
        if category:
            results = [v for v in results if v.category.lower() == category.lower()]
        
        return results[:limit]