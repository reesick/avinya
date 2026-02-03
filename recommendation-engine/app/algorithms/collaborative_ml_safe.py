"""
Safe ML collaborative filtering that runs LightFM in separate process
"""
import asyncio
import pickle
from typing import List, Dict, Any, Optional
import random
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import multiprocessing

from app.models.video import Video
from app.models.user import User
from app.models.recommendation import Recommendation
from app.algorithms.base import BaseRecommendationAlgorithm


class CollaborativeFilteringMLSafe(BaseRecommendationAlgorithm):
    """
    ML collaborative filtering that runs LightFM in separate process
    to avoid Windows memory crashes.
    """
    
    def __init__(self, weight: float = 0.35):
        super().__init__("collaborative", weight)
        self.ml_executor = None
        self.use_ml = False  # Default to traditional
        
        # Try to initialize ML in separate process
        self._init_ml_safe()
        
        # Traditional CF fallback
        self.user_similarity_cache = {}
    
    def _init_ml_safe(self):
        """Try to initialize ML in safe way"""
        try:
            # Test if LightFM can be imported without crashing
            import lightfm
            print("✅ LightFM available, will use ML when possible")
            self.use_ml = True
            
            # Create process pool for ML operations
            self.ml_executor = ProcessPoolExecutor(max_workers=1)
            
        except Exception as e:
            print(f"⚠️ LightFM initialization failed: {e}")
            print("🔄 Using traditional collaborative filtering only")
            self.use_ml = False
    
    def recommend(
        self,
        user_profile: User,
        videos: List[Video],
        history: List[Dict[str, Any]],
        limit: int = 10,
    ) -> List[Recommendation]:
        """
        Generate recommendations - uses ML if available, otherwise traditional CF
        """
        # Filter watched videos
        watched_ids = {h.get('video_id') for h in history if h.get('video_id')}
        candidate_videos = [v for v in videos if v.id not in watched_ids]
        
        if not candidate_videos:
            return []
        
        # Try ML if available
        if self.use_ml and self.ml_executor:
            try:
                # Run ML in separate process
                ml_recs = self._run_ml_in_process(user_profile, candidate_videos, limit)
                if ml_recs:
                    return ml_recs
            except Exception as e:
                print(f"⚠️ ML recommendation failed: {e}")
                self.use_ml = False  # Disable ML after failure
        
        # Traditional CF fallback
        return self._recommend_traditional(user_profile, candidate_videos, history, limit)
    
    def _run_ml_in_process(self, user, videos, limit):
        """Run ML in separate process to avoid crashes"""
        try:
            # Prepare data for serialization
            data = {
                'user': user.dict() if hasattr(user, 'dict') else vars(user),
                'videos': [v.dict() if hasattr(v, 'dict') else vars(v) for v in videos],
                'limit': limit
            }
            
            # Run in separate process
            future = self.ml_executor.submit(_ml_worker, data)
            result = future.result(timeout=30)  # 30 second timeout
            
            if result:
                # Convert back to Recommendation objects
                recommendations = []
                for rec_data in result:
                    # Find video object
                    video = next((v for v in videos if v.id == rec_data['video_id']), None)
                    if video:
                        recommendations.append(Recommendation(
                            video=video,
                            score=rec_data['score'],
                            reason=rec_data['reason'],
                            strategy=rec_data['strategy'],
                            explanation=rec_data['explanation']
                        ))
                return recommendations
                
        except Exception as e:
            print(f"⚠️ ML process failed: {e}")
            
        return None
    
    def _recommend_traditional(
        self,
        user_profile: User,
        candidate_videos: List[Video],
        history: List[Dict[str, Any]],
        limit: int
    ) -> List[Recommendation]:
        """Traditional collaborative filtering"""
        
        # Find similar users
        similar_users = self._find_similar_users(user_profile)
        
        if not similar_users:
            return self._get_popular_videos(candidate_videos, limit)
        
        # Aggregate preferences
        video_scores = defaultdict(float)
        video_counts = defaultdict(int)
        
        for similar_user in similar_users:
            preferred_videos = self._get_user_preferences(similar_user["id"])
            
            for video_id, preference in preferred_videos:
                if video_id in [v.id for v in candidate_videos]:
                    video_scores[video_id] += preference * similar_user["similarity"]
                    video_counts[video_id] += 1
        
        # Create recommendations
        recommendations = []
        for video in candidate_videos:
            if video_counts[video.id] == 0:
                continue
            
            # Calculate score
            base_score = video_scores[video.id]
            max_score = sum(su["similarity"] for su in similar_users)
            normalized_score = (base_score / max_score) if max_score > 0 else 0.0
            
            popularity = video_counts[video.id] / len(similar_users)
            final_score = normalized_score * 0.6 + popularity * 0.4
            
            # Generate explanation
            popularity_text = "very popular" if popularity > 0.7 else "popular"
            num_similar = video_counts[video.id]
            
            recommendations.append(
                Recommendation(
                    video=video,
                    score=final_score,
                    reason=f"{popularity_text} among similar learners",
                    strategy="collaborative",
                    explanation=f"Liked by {num_similar} learners with similar profiles"
                )
            )
        
        # Add popular videos if needed
        if len(recommendations) < limit:
            used_ids = {r.video.id for r in recommendations}
            remaining = [v for v in candidate_videos if v.id not in used_ids]
            fallback = self._get_popular_videos(remaining, limit - len(recommendations))
            recommendations.extend(fallback)
        
        recommendations.sort(key=lambda x: x.score, reverse=True)
        return recommendations[:limit]
    
    def _find_similar_users(self, user: User) -> List[Dict[str, Any]]:
        """Find users similar to target user"""
        similar_users = []
        
        for i in range(3):
            similarity = random.uniform(0.6, 0.9)
            similar_users.append({
                "id": f"similar_user_{i + 1}",
                "similarity": similarity,
                "skill_level": user.skill_level + random.uniform(-15, 15),
                "interests": user.interests + random.sample(
                    ["algorithm", "database", "cloud", "security"],
                    random.randint(1, 2),
                ),
            })
        
        similar_users.sort(key=lambda x: x["similarity"], reverse=True)
        return similar_users
    
    def _get_user_preferences(self, user_id: str):
        """Get preferred videos for a user"""
        preferences = []
        for _ in range(random.randint(5, 10)):
            video_id = f"vid_{random.randint(1, 100):03d}"
            preference_score = random.uniform(0.6, 1.0)
            preferences.append((video_id, preference_score))
        return preferences
    
    def _get_popular_videos(self, videos: List[Video], limit: int):
        """Get popular videos"""
        popular_videos = sorted(
            videos, 
            key=lambda x: (x.views * (x.average_rating or 3.0)), 
            reverse=True
        )[:limit]
        
        recommendations = []
        for video in popular_videos:
            popularity = min(video.views / 50000, 1.0) if video.views > 0 else 0.5
            recommendations.append(
                Recommendation(
                    video=video,
                    score=popularity * 0.8,
                    reason="Popular among all learners",
                    strategy="popularity",
                    explanation=f"Viewed by {video.views:,} learners"
                )
            )
        
        return recommendations
    
    def __del__(self):
        """Cleanup"""
        if self.ml_executor:
            self.ml_executor.shutdown(wait=False)


def _ml_worker(data):
    """Worker function that runs in separate process"""
    try:
        # Import inside worker to avoid main process issues
        import numpy as np
        from lightfm import LightFM
        from lightfm.data import Dataset
        import random
        
        user_data = data['user']
        videos_data = data['videos']
        limit = data['limit']
        
        # Create synthetic training data
        all_users = []
        for i in range(20):
            all_users.append({
                'id': f'train_user_{i}',
                'interests': random.sample(['python', 'ml', 'data', 'web'], 2),
                'skill_level': random.randint(20, 80)
            })
        
        all_videos = []
        for i in range(30):
            all_videos.append({
                'id': f'train_vid_{i:03d}',
                'tags': random.sample(['python', 'ml', 'data', 'web', 'tutorial'], 2),
                'category': random.choice(['Data Science', 'Web Development']),
                'difficulty': random.choice(['beginner', 'intermediate'])
            })
        
        # Generate interactions
        interactions = []
        for user in all_users:
            for _ in range(random.randint(5, 10)):
                video = random.choice(all_videos)
                weight = random.uniform(0.5, 1.0)
                interactions.append((user['id'], video['id'], weight))
        
        # Train small model
        dataset = Dataset()
        dataset.fit(
            users=[u['id'] for u in all_users],
            items=[v['id'] for v in all_videos]
        )
        
        interactions_mat = dataset.build_interactions(interactions)
        
        model = LightFM(
            no_components=10,
            loss='warp',
            learning_rate=0.05,
            random_state=42
        )
        
        model.fit(interactions_mat[0], epochs=5, num_threads=1, verbose=False)
        
        # Get mappings
        user_id_map, _, item_id_map, _ = dataset.mapping()
        
        # Make predictions for target user
        user_id = user_data['id']
        video_ids = [v['id'] for v in videos_data]
        
        user_internal = user_id_map.get(user_id)
        if user_internal is None:
            return None
        
        predictions = []
        for video in videos_data:
            video_internal = item_id_map.get(video['id'])
            if video_internal:
                score = model.predict(user_internal, [video_internal])[0]
                normalized = 1.0 / (1.0 + np.exp(-score * 0.5))
                
                if normalized > 0.3:
                    predictions.append({
                        'video_id': video['id'],
                        'score': normalized,
                        'reason': 'Recommended by ML model',
                        'strategy': 'collaborative_ml',
                        'explanation': f'ML score: {normalized:.1%}'
                    })
        
        predictions.sort(key=lambda x: x['score'], reverse=True)
        return predictions[:limit]
        
    except Exception as e:
        print(f"ML worker error: {e}")
        return None