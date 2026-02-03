from typing import List, Dict, Any, Optional
import asyncio
from collections import defaultdict
import numpy as np

from app.algorithms.content_based import ContentBasedAlgorithm
from app.algorithms.collaborative import CollaborativeFilteringAlgorithm
from app.algorithms.knowledge_based import KnowledgeBasedAlgorithm
from app.config import settings

from app.models.video import Video
from app.models.user import User
from app.models.recommendation import Recommendation


class HybridRecommendationEngine:
    """Hybrid engine combining all recommendation strategies with ML support"""

    def __init__(self):
        # Initialize all algorithms with ML support enabled
        self.algorithms = {
            "content": ContentBasedAlgorithm(weight=settings.content_based_weight),
            "collaborative": CollaborativeFilteringAlgorithm(
                weight=settings.collaborative_weight,
                use_ml=True  # Enable ML
            ),
            "knowledge": KnowledgeBasedAlgorithm(weight=settings.knowledge_based_weight),
        }

        self.algorithm_weights = {
            "content": settings.content_based_weight,
            "collaborative": settings.collaborative_weight,
            "knowledge": settings.knowledge_based_weight,
        }
        
        # Track which strategies were used
        self.strategies_used = set()
        
        print("🚀 Hybrid Recommendation Engine initialized with ML support")

    async def recommend(
        self,
        user_profile: User,
        videos: List[Video],
        history: List[Dict[str, Any]],
        limit: int = 10,
        strategies: Optional[List[str]] = None,
    ) -> List[Recommendation]:
        """
        Generate hybrid recommendations using specified strategies.
        Runs algorithms in parallel for better performance.
        """
        
        # Reset strategies tracking
        self.strategies_used.clear()
        
        # Use all strategies if none specified
        if not strategies:
            strategies = list(self.algorithms.keys())
        
        # Filter strategies to only available ones
        available_strategies = [s for s in strategies if s in self.algorithms]
        
        if not available_strategies:
            raise ValueError("No valid recommendation strategies specified")
        
        print(f"🎯 Using strategies: {available_strategies}")
        
        # Run algorithms in parallel
        tasks = []
        for strategy in available_strategies:
            algorithm = self.algorithms[strategy]
            
            # Handle async vs sync algorithms
            if hasattr(algorithm, 'recommend') and callable(getattr(algorithm, 'recommend')):
                if asyncio.iscoroutinefunction(algorithm.recommend):
                    # Async algorithm (like our enhanced collaborative)
                    task = algorithm.recommend(user_profile, videos, history, limit * 2)
                else:
                    # Sync algorithm - run in thread pool
                    task = asyncio.to_thread(
                        algorithm.recommend, user_profile, videos, history, limit * 2
                    )
                tasks.append((strategy, task))
        
        # Wait for all algorithms to complete
        results = {}
        for strategy, task in tasks:
            try:
                result = await task
                results[strategy] = result
                self.strategies_used.add(strategy)
                print(f"✅ {strategy} algorithm completed: {len(result)} recommendations")
            except Exception as e:
                print(f"❌ {strategy} algorithm failed: {e}")
                results[strategy] = []
        
        # If no results, return empty
        if not any(results.values()):
            return []
        
        # Combine results using ensemble
        combined = await self._ensemble_results(results, videos, limit)
        
        # Apply diversification
        final_recommendations = self._diversify_recommendations(combined, limit)
        
        print(f"🎉 Hybrid engine produced {len(final_recommendations)} recommendations")
        return final_recommendations

    async def _ensemble_results(
        self,
        results: Dict[str, List[Recommendation]],
        all_videos: List[Video],
        limit: int,
    ) -> List[Recommendation]:
        """
        Combine results from multiple algorithms using weighted ensemble.
        """
        # Create video score dictionary
        video_scores = defaultdict(float)
        video_recommendations = {}
        algorithm_counts = defaultdict(int)
        
        # Collect scores from all algorithms
        for strategy, recommendations in results.items():
            weight = self.algorithm_weights.get(strategy, 0.0)
            
            for rec in recommendations:
                video_id = rec.video.id
                
                # Weighted score
                weighted_score = rec.score * weight
                video_scores[video_id] += weighted_score
                algorithm_counts[video_id] += 1
                
                # Store first recommendation for this video
                if video_id not in video_recommendations:
                    video_recommendations[video_id] = rec
        
        # Create combined recommendations
        combined = []
        for video_id, score in video_scores.items():
            if video_id in video_recommendations:
                rec = video_recommendations[video_id]
                
                # Boost score if recommended by multiple algorithms
                algorithm_boost = min(algorithm_counts[video_id] * 0.1, 0.3)
                final_score = min(score + algorithm_boost, 1.0)
                
                # Create enhanced recommendation
                enhanced_rec = Recommendation(
                    video=rec.video,
                    score=final_score,
                    reason=f"Combined recommendation from {algorithm_counts[video_id]} strategies",
                    strategy="hybrid",
                    explanation=(
                        f"Score: {final_score:.1%}. "
                        f"Recommended by {algorithm_counts[video_id]} algorithms. "
                        f"Base reason: {rec.reason}"
                    )
                )
                combined.append(enhanced_rec)
        
        # Sort by score
        combined.sort(key=lambda x: x.score, reverse=True)
        return combined[:limit * 2]  # Return more for diversification

    def _diversify_recommendations(
        self,
        recommendations: List[Recommendation],
        limit: int,
    ) -> List[Recommendation]:
        """
        Ensure diversity in recommendations by category and difficulty.
        """
        if len(recommendations) <= limit:
            return recommendations
        
        # Track categories and difficulties
        selected = []
        categories_used = set()
        difficulties_used = defaultdict(int)
        
        # Target distribution
        target_difficulty_dist = {
            "beginner": 0.3,
            "intermediate": 0.5,
            "advanced": 0.2,
        }
        
        for rec in recommendations:
            if len(selected) >= limit:
                break
            
            video = rec.video
            category = video.category
            difficulty = video.difficulty.value if hasattr(video.difficulty, 'value') else video.difficulty
            
            # Check category diversity
            if len(categories_used) < 3 or category not in categories_used:
                categories_used.add(category)
                selected.append(rec)
                difficulties_used[difficulty] += 1
                continue
            
            # Check difficulty distribution
            current_count = difficulties_used.get(difficulty, 0)
            target_count = int(target_difficulty_dist.get(difficulty, 0.33) * limit)
            
            if current_count < target_count:
                selected.append(rec)
                difficulties_used[difficulty] += 1
        
        # If we still need more, add highest scoring remaining
        if len(selected) < limit:
            remaining = [r for r in recommendations if r not in selected]
            remaining.sort(key=lambda x: x.score, reverse=True)
            selected.extend(remaining[:limit - len(selected)])
        
        return selected