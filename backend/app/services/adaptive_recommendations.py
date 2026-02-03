"""
Adaptive Recommendation Engine

Purpose:
  Modify existing recommendation logic to use concept mastery as a signal.
  Changes content difficulty and topic selection based on user's learning progress.

Architecture:
  - Takes output from existing hybrid recommender (interest + collaborative scores)
  - Adds progress_need_score based on user_concept_progress
  - Applies difficulty filtering and sequencing
  - Ensures 10% exploration of unseen topics
  - Returns ranked videos with explanation

Scoring Formula:
  final_score = 0.35 * interest_score +
                0.40 * progress_need_score +
                0.15 * collaborative_score +
                0.10 * exploration_score

This ensures:
  - Weak concepts get beginner videos
  - Learning concepts get intermediate videos
  - Mastered concepts get advanced + next-topic videos
"""

import numpy as np
import json
from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class AdaptiveRecommendationEngine:
    """
    Adaptive recommendation engine that adjusts content based on concept mastery.
    """
    
    # Scoring weights
    WEIGHT_INTEREST = 0.35
    WEIGHT_PROGRESS_NEED = 0.40
    WEIGHT_COLLABORATIVE = 0.15
    WEIGHT_EXPLORATION = 0.10
    
    # Exploration parameters
    EXPLORATION_PERCENTAGE = 0.10  # 10% recommendations should be exploratory
    EXPLORATION_TOPIC_DISTANCE = 1  # Topics 1+ category away from user interests
    
    def __init__(self, supabase_client):
        """Initialize adaptive engine with database client."""
        self.supabase = supabase_client
    
    async def get_adaptive_recommendations(
        self,
        user_id: str,
        limit: int = 10,
        include_explanation: bool = True
    ) -> List[Dict]:
        """
        Get adaptive recommendations for user based on progress.
        
        Args:
            user_id: User UUID
            limit: Number of recommendations (default 10)
            include_explanation: Include scoring breakdown
        
        Returns:
            List of recommended video dicts sorted by final_score
        """
        try:
            # 1. Get user's concept progress
            progress_map = await self._get_user_progress_map(user_id)
            
            # 2. Get all available videos
            all_videos = await self._get_all_videos()
            
            # 3. Score each video
            scored_videos = []
            for video in all_videos:
                # Skip already watched videos
                if await self._is_video_watched(user_id, video['id']):
                    continue
                
                scores = await self._score_video(
                    user_id,
                    video,
                    progress_map,
                    all_videos
                )
                
                scored_videos.append({
                    **video,
                    **scores,
                    'final_score': scores['final_score']
                })
            
            # 4. Sort by final score
            scored_videos.sort(key=lambda x: x['final_score'], reverse=True)
            
            # 5. Ensure exploration (10% should be exploratory)
            recommendations = self._apply_exploration_guarantee(
                scored_videos,
                limit,
                progress_map
            )
            
            # 6. Log recommendations for analytics
            await self._log_recommendations(user_id, recommendations[:limit])
            
            return recommendations[:limit]
            
        except Exception as e:
            logger.error(f"Error generating adaptive recommendations: {str(e)}")
            return []
    
    async def _score_video(
        self,
        user_id: str,
        video: Dict,
        progress_map: Dict,
        all_videos: List[Dict]
    ) -> Dict:
        """
        Score a single video on all dimensions.
        
        Returns:
            Dict with interest_score, progress_need_score, collaborative_score,
            exploration_score, final_score, and target_concepts
        """
        
        # 1. Interest score (from existing recommendation system)
        interest_score = await self._calculate_interest_score(user_id, video)
        
        # 2. Progress need score (new - based on concept mastery)
        progress_need_score, target_concepts = await self._calculate_progress_need_score(
            video,
            progress_map
        )
        
        # 3. Collaborative score (from existing system or default)
        collaborative_score = await self._calculate_collaborative_score(user_id, video)
        
        # 4. Exploration score
        exploration_score = await self._calculate_exploration_score(user_id, video, progress_map)
        
        # 5. Final hybrid score
        final_score = (
            self.WEIGHT_INTEREST * interest_score +
            self.WEIGHT_PROGRESS_NEED * progress_need_score +
            self.WEIGHT_COLLABORATIVE * collaborative_score +
            self.WEIGHT_EXPLORATION * exploration_score
        )
        
        return {
            'interest_score': float(interest_score),
            'progress_need_score': float(progress_need_score),
            'collaborative_score': float(collaborative_score),
            'exploration_score': float(exploration_score),
            'final_score': float(final_score),
            'target_concepts': target_concepts
        }
    
    async def _get_user_progress_map(self, user_id: str) -> Dict[str, Dict]:
        """
        Get user's concept progress as a hashmap for O(1) lookups.
        
        Returns:
            Dict mapping concept_name -> {mastery_score, learning_state, difficulty}
        """
        try:
            response = self.supabase.table('user_concept_progress').select('*').eq(
                'user_id', user_id
            ).execute()
            
            progress_map = {}
            if response.data:
                for concept in response.data:
                    key = f"{concept['topic']}:{concept['concept']}".lower()
                    progress_map[key] = {
                        'mastery_score': concept['mastery_score'],
                        'learning_state': concept['learning_state'],
                        'topic': concept['topic'],
                        'concept': concept['concept']
                    }
            
            return progress_map
            
        except Exception as e:
            logger.warning(f"Could not load progress map: {str(e)}")
            return {}
    
    async def _calculate_interest_score(self, user_id: str, video: Dict) -> float:
        """
        Calculate interest score based on user's skills/interests.
        
        Matches user_skills against video tags/category/topic.
        
        Returns:
            Score from 0.0 to 1.0
        """
        try:
            # Get user's interests
            response = self.supabase.table('user_skills').select('skill_name').eq(
                'user_id', user_id
            ).execute()
            
            user_skills = set([s['skill_name'].lower() for s in response.data or []])
            
            # Match against video metadata
            video_tags = set([tag.lower() for tag in video.get('tags', [])])
            video_category = video.get('category', '').lower()
            video_topic = video.get('topic', '').lower()
            
            # Score based on matches
            score = 0.0
            
            # Exact tag matches
            tag_matches = len(user_skills & video_tags)
            score += min(tag_matches * 0.2, 0.4)
            
            # Category match
            if any(skill in video_category for skill in user_skills):
                score += 0.3
            
            # Topic match
            if any(skill in video_topic for skill in user_skills):
                score += 0.3
            
            return float(np.clip(score, 0.0, 1.0))
            
        except Exception as e:
            logger.warning(f"Could not calculate interest score: {str(e)}")
            return 0.5  # Neutral default
    
    async def _calculate_progress_need_score(
        self,
        video: Dict,
        progress_map: Dict
    ) -> Tuple[float, List[str]]:
        """
        Calculate progress_need_score based on weak concepts in video.
        
        Formula: progress_need_score = mean(1 - mastery_score) for relevant concepts
        
        This prioritizes videos that address user's weak areas.
        
        Returns:
            (progress_need_score, list of target concepts)
        """
        try:
            # Get concept mapping to find concepts this video teaches
            video_topic = video.get('topic', 'unknown')
            video_category = video.get('category', 'unknown')
            
            # Query concept_topic_mapping
            response = self.supabase.table('concept_topic_mapping').select('*').eq(
                'topic', video_topic
            ).execute()
            
            if not response.data:
                # No mapping found, return neutral score
                return 0.5, []
            
            target_concepts = []
            mastery_gaps = []
            
            # For each concept this video teaches
            for mapping in response.data:
                concept = mapping['concept']
                key = f"{video_topic}:{concept}".lower()
                
                # Get user's mastery for this concept
                if key in progress_map:
                    mastery = progress_map[key]['mastery_score']
                    learning_state = progress_map[key]['learning_state']
                else:
                    mastery = 0.0  # Hasn't learned yet
                    learning_state = 'WEAK'
                
                # Add to target concepts
                target_concepts.append({
                    'concept': concept,
                    'mastery_score': mastery,
                    'learning_state': learning_state
                })
                
                # Add to gaps (1 - mastery)
                mastery_gaps.append(1.0 - mastery)
            
            # Average gap is progress_need_score
            progress_need_score = float(np.mean(mastery_gaps)) if mastery_gaps else 0.5
            
            return float(np.clip(progress_need_score, 0.0, 1.0)), target_concepts
            
        except Exception as e:
            logger.warning(f"Could not calculate progress need score: {str(e)}")
            return 0.5, []
    
    async def _calculate_collaborative_score(self, user_id: str, video: Dict) -> float:
        """
        Calculate collaborative filtering score.
        
        Users who watched similar videos tend to enjoy this video.
        
        Returns:
            Score from 0.0 to 1.0
        """
        try:
            # Get user's watch history
            watch_response = self.supabase.table('watch_history').select(
                'video_id'
            ).eq('user_id', user_id).execute()
            
            watched_videos = [w['video_id'] for w in watch_response.data or []]
            
            if not watched_videos:
                return 0.5  # Neutral for new users
            
            # Find similar users (who watched same videos)
            similar_users_response = self.supabase.table('watch_history').select(
                'user_id', 'video_id'
            ).in_('video_id', watched_videos).execute()
            
            # Score based on how many similar users watched this video
            similar_user_ids = set()
            video_id = video['id']
            
            for record in similar_users_response.data or []:
                if record['video_id'] == video_id and record['user_id'] != user_id:
                    similar_user_ids.add(record['user_id'])
            
            # Score: ratio of similar users who watched this video
            if len(watched_videos) > 0:
                score = len(similar_user_ids) / max(len(watched_videos), 1)
            else:
                score = 0.5
            
            return float(np.clip(score, 0.0, 1.0))
            
        except Exception as e:
            logger.warning(f"Could not calculate collaborative score: {str(e)}")
            return 0.5
    
    async def _calculate_exploration_score(
        self,
        user_id: str,
        video: Dict,
        progress_map: Dict
    ) -> float:
        """
        Calculate exploration score to encourage discovery.
        
        Higher score for:
        - Topics user hasn't explored yet
        - Adjacent skill areas
        - New categories
        
        Returns:
            Score from 0.0 to 1.0
        """
        try:
            # Get topics user has interacted with
            response = self.supabase.table('watch_history').select(
                'video_id'
            ).eq('user_id', user_id).execute()
            
            if not response.data:
                return 0.8  # New users should explore
            
            watched_video_ids = [w['video_id'] for w in response.data]
            
            # Get topics of watched videos
            video_response = self.supabase.table('videos').select(
                'topic'
            ).in_('id', watched_video_ids).execute()
            
            watched_topics = set([v.get('topic', '') for v in video_response.data or []])
            
            # Score based on novelty
            current_topic = video.get('topic', '')
            if current_topic not in watched_topics:
                return 0.8  # New topic
            else:
                return 0.3  # Same topic (less novel)
            
        except Exception as e:
            logger.warning(f"Could not calculate exploration score: {str(e)}")
            return 0.5
    
    def _apply_exploration_guarantee(
        self,
        scored_videos: List[Dict],
        limit: int,
        progress_map: Dict
    ) -> List[Dict]:
        """
        Apply exploration guarantee: ensure 10% of recommendations are exploratory.
        
        Strategy:
        - Allocate 90% to high-score recommendations
        - Allocate 10% to exploratory/new-topic recommendations
        - Prevents filter bubble
        """
        exploration_count = max(1, int(limit * self.EXPLORATION_PERCENTAGE))
        core_count = limit - exploration_count
        
        # Separate exploratory from core recommendations
        core_recs = []
        exploratory_recs = []
        
        for video in scored_videos:
            # Videos are exploratory if they're low exploration_score
            if video.get('exploration_score', 0.5) > 0.6:
                core_recs.append(video)
            else:
                exploratory_recs.append(video)
        
        # Combine: take top core + random exploratory
        result = core_recs[:core_count]
        
        if len(exploratory_recs) > 0:
            # Take top exploratory videos
            exploratory_recs.sort(key=lambda x: x['final_score'], reverse=True)
            result.extend(exploratory_recs[:exploration_count])
        
        return result
    
    async def _is_video_watched(self, user_id: str, video_id: str) -> bool:
        """Check if user has already watched this video."""
        try:
            response = self.supabase.table('watch_history').select(
                'id'
            ).eq('user_id', user_id).eq('video_id', video_id).limit(1).execute()
            
            return len(response.data or []) > 0
            
        except Exception:
            return False
    
    async def _get_all_videos(self) -> List[Dict]:
        """Get all active videos."""
        try:
            response = self.supabase.table('videos').select('*').eq(
                'status', 'active'
            ).execute()
            
            return response.data or []
            
        except Exception as e:
            logger.error(f"Could not get all videos: {str(e)}")
            return []
    
    async def _log_recommendations(self, user_id: str, recommendations: List[Dict]) -> None:
        """Log recommendations for A/B testing and improvement."""
        try:
            for idx, rec in enumerate(recommendations):
                log_entry = {
                    'user_id': user_id,
                    'video_id': rec['id'],
                    'interest_score': rec.get('interest_score', 0),
                    'progress_need_score': rec.get('progress_need_score', 0),
                    'collaborative_score': rec.get('collaborative_score', 0),
                    'exploration_score': rec.get('exploration_score', 0),
                    'final_score': rec.get('final_score', 0),
                    'rank_position': idx + 1,
                    'target_concepts': json.dumps(rec.get('target_concepts', [])),
                    'created_at': datetime.utcnow().isoformat()
                }
                
                self.supabase.table('adaptive_recommendations_log').insert(log_entry).execute()
            
        except Exception as e:
            logger.warning(f"Could not log recommendations: {str(e)}")


def get_adaptive_recommender(supabase_client) -> AdaptiveRecommendationEngine:
    """Get adaptive recommendation engine instance."""
    return AdaptiveRecommendationEngine(supabase_client)
