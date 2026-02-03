"""
Concept Progress Tracking Service

Purpose:
  Manages user_concept_progress table updates after quiz submissions.
  Orchestrates:
    1. Feature extraction from quiz data
    2. XGBoost mastery prediction
    3. Exponential moving average smoothing
    4. Learning state classification
    5. Database persistence

Architecture:
  - Single source of truth: user_concept_progress table
  - Atomic updates using exponential moving average
  - Caches features for fast re-computation
  - Tracks learning velocity for adaptive recommendations
"""

from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
import json
import logging
import numpy as np

from app.ml.concept_mastery_predictor import get_predictor
from app.ml.feature_extraction import (
    ConceptFeatureExtractor,
    ConceptLearningStateClassifier
)

logger = logging.getLogger(__name__)


class ConceptProgressTracker:
    """
    Service for tracking and updating concept mastery progress.
    """
    
    # Exponential moving average weight
    EMA_ALPHA = 0.3  # 30% new prediction, 70% previous mastery
    
    # Minimum confidence to update mastery
    MIN_CONFIDENCE = 0.5
    
    def __init__(self, supabase_client):
        """
        Initialize progress tracker.
        
        Args:
            supabase_client: Supabase async client instance
        """
        self.supabase = supabase_client
        self.predictor = get_predictor()
    
    async def update_progress_from_quiz_submission(
        self,
        user_id: str,
        quiz_id: str,
        video_id: str,
        question_answers: List[Dict],
        quiz_data: Dict,
        quiz_result: Dict,
        topic: str
    ) -> Dict:
        """
        Main entry point: Update progress from quiz submission.
        
        Args:
            user_id: User UUID
            quiz_id: Quiz UUID
            video_id: Video UUID
            question_answers: List of answered questions
            quiz_data: Full quiz object with questions
            quiz_result: Quiz result with score, difficulty, attempt_number
            topic: Subject topic
        
        Returns:
            Summary dict with updated concepts and new mastery scores
        """
        logger.info(f"Updating progress for user {user_id} on quiz {quiz_id}")
        
        try:
            # Extract features for each concept
            features_list = ConceptFeatureExtractor.extract_features_from_quiz_submission(
                self.supabase,
                user_id,
                quiz_id,
                video_id,
                question_answers,
                quiz_data,
                quiz_result
            )
            
            if not features_list:
                logger.warning(f"No features extracted for quiz {quiz_id}")
                return {'updated_concepts': [], 'summary': 'No concepts found'}
            
            # Predict mastery for each concept
            updated_concepts = []
            for features in features_list:
                concept = await self._update_single_concept(
                    user_id,
                    topic,
                    features,
                    quiz_result
                )
                if concept:
                    updated_concepts.append(concept)
            
            logger.info(f"Updated {len(updated_concepts)} concept records")
            
            return {
                'updated_concepts': updated_concepts,
                'summary': f"Updated mastery for {len(updated_concepts)} concepts"
            }
            
        except Exception as e:
            logger.error(f"Error updating progress: {str(e)}")
            return {'error': str(e)}
    
    async def _update_single_concept(
        self,
        user_id: str,
        topic: str,
        features: Dict,
        quiz_result: Dict
    ) -> Optional[Dict]:
        """
        Update mastery for a single concept.
        
        Process:
        1. Predict mastery using XGBoost
        2. Apply exponential moving average smoothing
        3. Classify learning state
        4. Calculate learning velocity
        5. Persist to database
        
        Returns:
            Updated concept record or None if update failed
        """
        try:
            # Predict mastery
            predicted_mastery, confidence, importance = self.predictor.predict(features)
            
            # Skip update if confidence too low
            if confidence < self.MIN_CONFIDENCE:
                logger.debug(f"Skipping update due to low confidence: {confidence:.2f}")
                return None
            
            # Get previous mastery for smoothing
            previous_progress = await self._get_previous_progress(user_id, topic, features)
            previous_mastery = previous_progress.get('mastery_score', 0.0) if previous_progress else 0.0
            
            # Apply exponential moving average
            smoothed_mastery = self._apply_ema(predicted_mastery, previous_mastery)
            
            # Classify learning state
            learning_state = ConceptLearningStateClassifier.classify(smoothed_mastery, confidence)
            
            # Calculate learning velocity
            if previous_progress and previous_progress.get('last_updated'):
                last_update = previous_progress['last_updated']
                if isinstance(last_update, str):
                    last_update = datetime.fromisoformat(last_update.replace('Z', '+00:00'))
                days_elapsed = (datetime.now(last_update.tzinfo) - last_update).days
                velocity = ConceptLearningStateClassifier.get_learning_velocity(
                    previous_mastery,
                    smoothed_mastery,
                    max(days_elapsed, 1)
                )
            else:
                velocity = 0.0
            
            # Update recent accuracy
            recent_accuracy = features.get('quiz_score', 0.0)
            
            # Extract concept name from features context
            concept_name = await self._infer_concept_name(topic, features)
            
            # Upsert to database
            update_data = {
                'user_id': user_id,
                'topic': topic,
                'concept': concept_name,
                'mastery_score': float(np.clip(smoothed_mastery, 0.0, 1.0)),
                'confidence_score': float(np.clip(confidence, 0.0, 1.0)),
                'learning_state': learning_state,
                'learning_velocity': float(np.clip(velocity, -1.0, 1.0)),
                'recent_accuracy': float(np.clip(recent_accuracy, 0.0, 1.0)),
                'last_updated': datetime.utcnow().isoformat(),
                'last_quiz_date': datetime.utcnow().isoformat(),
                'total_attempts': (previous_progress.get('total_attempts', 0) if previous_progress else 0) + 1,
                'correct_attempts': (previous_progress.get('correct_attempts', 0) if previous_progress else 0) + (1 if features.get('is_correct') else 0),
                'xgb_features_cache': json.dumps({k: float(v) for k, v in features.items()}),
                'last_feature_extraction_date': datetime.utcnow().isoformat()
            }
            
            # Upsert (insert or update)
            response = await self._upsert_concept_progress(update_data)
            
            if response:
                logger.info(f"Updated {concept_name}: mastery={smoothed_mastery:.3f}, state={learning_state}")
                return {
                    'topic': topic,
                    'concept': concept_name,
                    'mastery_score': update_data['mastery_score'],
                    'learning_state': learning_state,
                    'learning_velocity': update_data['learning_velocity'],
                    'confidence': confidence,
                    'feature_importance': importance
                }
            
            return None
            
        except Exception as e:
            logger.error(f"Error updating single concept: {str(e)}")
            return None
    
    def _apply_ema(self, new_value: float, previous_value: float) -> float:
        """
        Apply exponential moving average smoothing.
        
        Formula: EMA = α * new_value + (1 - α) * previous_value
        
        Where α = EMA_ALPHA (0.3 by default)
        
        This prevents drastic swings in mastery estimates.
        """
        smoothed = self.EMA_ALPHA * new_value + (1 - self.EMA_ALPHA) * previous_value
        return float(np.clip(smoothed, 0.0, 1.0))
    
    async def _get_previous_progress(
        self,
        user_id: str,
        topic: str,
        features: Dict
    ) -> Optional[Dict]:
        """
        Query user_concept_progress for previous record.
        
        Returns:
            Previous progress record or None
        """
        try:
            # Try to infer concept name for lookup
            concept_name = await self._infer_concept_name(topic, features)
            
            response = self.supabase.table('user_concept_progress').select('*').eq(
                'user_id', user_id
            ).eq('topic', topic).eq('concept', concept_name).limit(1).execute()
            
            if response.data and len(response.data) > 0:
                return response.data[0]
            
            return None
            
        except Exception as e:
            logger.warning(f"Could not get previous progress: {str(e)}")
            return None
    
    async def _infer_concept_name(self, topic: str, features: Dict) -> str:
        """
        Infer concept name from topic and features.
        
        In production, this would be extracted from the question's concept_tags.
        For now, use topic as default.
        """
        # TODO: Extract from question metadata when available
        return topic
    
    async def _upsert_concept_progress(self, update_data: Dict) -> Optional[Dict]:
        """
        Upsert concept progress record (insert if new, update if exists).
        
        Uses unique constraint on (user_id, topic, concept).
        """
        try:
            response = self.supabase.table('user_concept_progress').upsert(
                update_data,
                on_conflict='user_id,topic,concept'
            ).execute()
            
            return response.data[0] if response.data else None
            
        except Exception as e:
            logger.error(f"Error upserting concept progress: {str(e)}")
            return None
    
    async def get_progress_summary(self, user_id: str) -> Dict:
        """
        Get summary of user's concept mastery across all topics.
        
        Returns:
            Dict with weak concepts, learning concepts, mastered concepts,
            and aggregated learning metrics.
        """
        try:
            # Query all concepts for user
            response = self.supabase.table('user_concept_progress').select('*').eq(
                'user_id', user_id
            ).execute()
            
            if not response.data:
                return {
                    'user_id': user_id,
                    'weak_concepts': [],
                    'learning_concepts': [],
                    'mastered_concepts': [],
                    'summary': 'No progress data yet'
                }
            
            concepts = response.data
            
            # Classify concepts
            weak = [c for c in concepts if c['learning_state'] == 'WEAK']
            learning = [c for c in concepts if c['learning_state'] == 'LEARNING']
            mastered = [c for c in concepts if c['learning_state'] == 'MASTERED']
            
            # Calculate aggregate metrics
            avg_mastery = np.mean([c['mastery_score'] for c in concepts])
            avg_velocity = np.mean([c['learning_velocity'] for c in concepts])
            total_attempts = sum(c['total_attempts'] for c in concepts)
            overall_accuracy = sum(c['correct_attempts'] for c in concepts) / max(total_attempts, 1)
            
            return {
                'user_id': user_id,
                'weak_concepts': [self._concept_summary(c) for c in weak],
                'learning_concepts': [self._concept_summary(c) for c in learning],
                'mastered_concepts': [self._concept_summary(c) for c in mastered],
                'aggregate': {
                    'total_concepts_tracked': len(concepts),
                    'average_mastery': float(avg_mastery),
                    'average_learning_velocity': float(avg_velocity),
                    'overall_accuracy': float(overall_accuracy),
                    'total_quiz_attempts': total_attempts
                },
                'recommendations': self._generate_recommendations(weak, learning, mastered)
            }
            
        except Exception as e:
            logger.error(f"Error getting progress summary: {str(e)}")
            return {'error': str(e)}
    
    @staticmethod
    def _concept_summary(concept: Dict) -> Dict:
        """Format concept data for API response."""
        return {
            'topic': concept['topic'],
            'concept': concept['concept'],
            'mastery_score': float(concept['mastery_score']),
            'learning_state': concept['learning_state'],
            'learning_velocity': float(concept['learning_velocity']),
            'total_attempts': concept['total_attempts'],
            'last_updated': concept['last_updated']
        }
    
    @staticmethod
    def _generate_recommendations(weak: List[Dict], learning: List[Dict], mastered: List[Dict]) -> List[str]:
        """Generate learning recommendations based on progress."""
        recommendations = []
        
        if weak:
            weak_count = len(weak)
            weak_concepts = ', '.join([c['concept'] for c in weak[:3]])
            recommendations.append(
                f"⚠️ Focus on {weak_concepts}{'...' if weak_count > 3 else ''} ({weak_count} weak concept{'s' if weak_count > 1 else ''})"
            )
        
        if learning:
            learning_count = len(learning)
            recommendations.append(
                f"📚 Keep practicing: {learning_count} concept{'s' if learning_count > 1 else ''} in progress"
            )
        
        if mastered:
            mastered_count = len(mastered)
            recommendations.append(
                f"✅ Great job mastering {mastered_count} concept{'s' if mastered_count > 1 else ''}!"
            )
        
        if not weak and not learning and mastered:
            recommendations.append("🎯 All concepts mastered! Ready for advanced topics.")
        
        return recommendations


# Singleton instance for dependency injection
_progress_tracker_instance = None


def get_progress_tracker(supabase_client) -> ConceptProgressTracker:
    """Get or create progress tracker instance."""
    global _progress_tracker_instance
    if _progress_tracker_instance is None:
        _progress_tracker_instance = ConceptProgressTracker(supabase_client)
    return _progress_tracker_instance
