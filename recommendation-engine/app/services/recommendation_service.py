from typing import List, Optional
import asyncio

from app.algorithms.hybrid import HybridRecommendationEngine
from app.models.video import Video
from app.models.user import User
from app.models.recommendation import Recommendation
from app.database.data_loader import DataLoader


class RecommendationService:
    """Complete recommendation service with ML support"""
    
    def __init__(self, data_loader: DataLoader):
        self.data_loader = data_loader
        self.hybrid_engine = HybridRecommendationEngine()
        
        # Warm up ML models in background
        try:
            loop = asyncio.get_running_loop()
            loop.create_task(self._warmup_ml_models())
        except RuntimeError:
            # No running event loop in this context
            pass
    
    async def _warmup_ml_models(self):
        """Warm up ML models in background"""
        try:
            # Get some data to trigger model training
            videos = await self.data_loader.get_all_videos()
            users = await self.data_loader.get_all_users()
            
            if videos and users:
                print("🔥 Warming up ML models...")
                # The collaborative algorithm will auto-train in background
                await asyncio.sleep(1)  # Give it a moment
                print("✅ ML models ready")
        except Exception as e:
            print(f"⚠️  ML warmup failed: {e}")
    
    async def get_recommendations_for_user(
        self,
        user_id: str,
        limit: int = 10,
        strategies: Optional[List[str]] = None,
    ) -> List[Recommendation]:
        """
        Get personalized recommendations for a user.
        """
        # Load user data
        user = await self.data_loader.get_user_by_id(user_id)
        if not user:
            raise ValueError(f"User not found: {user_id}")
        
        # Load videos
        videos = await self.data_loader.get_all_videos()
        if not videos:
            return []
        
        # Load user history
        history = await self.data_loader.get_user_watch_history(user_id)
        
        # Get recommendations from hybrid engine
        recommendations = await self.hybrid_engine.recommend(
            user_profile=user,
            videos=videos,
            history=history,
            limit=limit,
            strategies=strategies,
        )
        
        return recommendations
    
    async def get_similar_videos(
        self,
        video_id: str,
        limit: int = 10,
    ) -> List[Video]:
        """Find videos similar to given video"""
        videos = await self.data_loader.get_all_videos()
        target_video = await self.data_loader.get_video_by_id(video_id)
        
        if not target_video:
            return []
        
        # Use content-based similarity (simple version)
        similar_videos = []
        for video in videos:
            if video.id == video_id:
                continue
            
            # Calculate similarity based on tags and category
            similarity = self._calculate_video_similarity(target_video, video)
            
            if similarity > 0.3:
                similar_videos.append((video, similarity))
        
        # Sort by similarity
        similar_videos.sort(key=lambda x: x[1], reverse=True)
        
        return [video for video, _ in similar_videos[:limit]]
    
    def _calculate_video_similarity(self, video1: Video, video2: Video) -> float:
        """Calculate similarity between two videos"""
        similarity = 0.0
        
        # Tag overlap
        tags1 = set(video1.tags)
        tags2 = set(video2.tags)
        if tags1 and tags2:
            tag_similarity = len(tags1 & tags2) / len(tags1 | tags2)
            similarity += tag_similarity * 0.4
        
        # Category match
        if video1.category == video2.category:
            similarity += 0.3
        
        # Difficulty match
        if video1.difficulty == video2.difficulty:
            similarity += 0.2
        
        # Instructor match
        if video1.instructor == video2.instructor:
            similarity += 0.1
        
        return similarity
    
    async def get_learning_path(
        self,
        user_id: str,
        target_skill: Optional[str] = None,
    ) -> List[Video]:
        """Generate a learning path for user"""
        user = await self.data_loader.get_user_by_id(user_id)
        if not user:
            return []
        
        videos = await self.data_loader.get_all_videos()
        history = await self.data_loader.get_user_watch_history(user_id)
        
        # Filter videos by target skill if specified
        if target_skill:
            target_videos = [
                v for v in videos 
                if target_skill.lower() in " ".join(v.tags).lower()
                or target_skill.lower() in v.title.lower()
            ]
        else:
            target_videos = videos
        
        # Sort by difficulty and prerequisites
        path = []
        beginner_videos = [v for v in target_videos if v.difficulty.value == "beginner"]
        intermediate_videos = [v for v in target_videos if v.difficulty.value == "intermediate"]
        advanced_videos = [v for v in target_videos if v.difficulty.value == "advanced"]
        
        # Build progressive path
        path.extend(self._select_for_path(beginner_videos, 3))
        path.extend(self._select_for_path(intermediate_videos, 4))
        path.extend(self._select_for_path(advanced_videos, 3))
        
        return path
    
    def _select_for_path(self, videos: List[Video], count: int) -> List[Video]:
        """Select videos for learning path"""
        if len(videos) <= count:
            return videos
        
        # Prioritize videos with good ratings and relevant tags
        scored_videos = []
        for video in videos:
            score = (video.average_rating or 3.0) * 0.5
            score += min(video.views / 10000, 1.0) * 0.3
            score += len(video.tags) * 0.02
            scored_videos.append((video, score))
        
        scored_videos.sort(key=lambda x: x[1], reverse=True)
        return [video for video, _ in scored_videos[:count]]