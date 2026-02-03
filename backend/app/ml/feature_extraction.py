"""
Feature Extraction for Concept Mastery Prediction

Purpose:
  Extract ML features from quiz submission data to feed into XGBoost model.
  Bridges raw quiz_results data and concept-level feature vectors.

Process:
  1. On quiz submission, extract per-question features
  2. Query related watch_history for video completion %
  3. Query previous attempts for this user+concept
  4. Calculate temporal features (days_since_last_attempt, etc.)
  5. Return normalized feature dict for prediction

Output:
  Feature dict compatible with ConceptMasteryPredictor.predict()
"""

from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
import numpy as np
import logging

logger = logging.getLogger(__name__)


class ConceptFeatureExtractor:
    """
    Extract features from quiz data for concept mastery prediction.
    
    Requires access to Supabase for querying quiz_results and watch_history.
    """
    
    # Difficulty encoding
    DIFFICULTY_MAPPING = {
        'beginner': 0,
        'intermediate': 1,
        'advanced': 2,
        'expert': 3
    }
    
    @staticmethod
    def extract_features_from_quiz_submission(
        supabase_client,
        user_id: str,
        quiz_id: str,
        video_id: str,
        question_answers: List[Dict],
        quiz_data: Dict,
        quiz_result: Dict
    ) -> List[Dict]:
        """
        Extract features for each concept from a quiz submission.
        
        Args:
            supabase_client: Supabase async client
            user_id: User UUID
            quiz_id: Quiz UUID
            video_id: Video UUID
            question_answers: List of dicts with 'question_id', 'selected_answer', 'is_correct', 'time_spent'
            quiz_data: Quiz object with questions JSONB field
            quiz_result: Quiz result object with score, difficulty
        
        Returns:
            List of feature dicts, one per concept-question pair
        """
        features_list = []
        questions = quiz_data.get('questions', [])
        
        # Get video completion percentage from watch_history
        video_completion = ConceptFeatureExtractor._get_video_completion(
            supabase_client, user_id, video_id
        )
        
        # Process each question
        for i, question in enumerate(questions):
            answer = question_answers[i] if i < len(question_answers) else {}
            concepts = question.get('concept_tags', [])
            
            # Each question might teach multiple concepts
            for concept in concepts:
                features = ConceptFeatureExtractor._extract_single_concept_features(
                    supabase_client=supabase_client,
                    user_id=user_id,
                    concept=concept,
                    topic=quiz_data.get('topic', 'unknown'),
                    question=question,
                    answer=answer,
                    quiz_result=quiz_result,
                    video_completion=video_completion
                )
                if features:
                    features_list.append(features)
        
        logger.info(f"Extracted features for {len(features_list)} concept instances")
        return features_list
    
    @staticmethod
    def _extract_single_concept_features(
        supabase_client,
        user_id: str,
        concept: str,
        topic: str,
        question: Dict,
        answer: Dict,
        quiz_result: Dict,
        video_completion: float
    ) -> Optional[Dict]:
        """
        Extract features for a single concept from one question.
        
        Returns:
            Feature dict or None if extraction fails
        """
        try:
            # Basic features from question answer
            is_correct = answer.get('is_correct', 0)
            time_spent = answer.get('time_spent', 30)  # Default 30 seconds
            
            # Quiz-level features
            quiz_difficulty = quiz_result.get('difficulty', 'intermediate')
            quiz_difficulty_encoded = ConceptFeatureExtractor.DIFFICULTY_MAPPING.get(
                quiz_difficulty, 1
            )
            attempt_number = quiz_result.get('attempt_number', 1)
            quiz_score = quiz_result.get('score', 50)
            
            # Question difficulty factor (derived from question)
            question_difficulty_factor = ConceptFeatureExtractor._estimate_question_difficulty(
                question
            )
            
            # Video features
            video_completion_percentage = video_completion
            
            # Temporal features
            days_since_last_attempt = ConceptFeatureExtractor._get_days_since_last_concept_attempt(
                supabase_client, user_id, concept
            )
            
            # Previous mastery score for this concept (if exists)
            previous_mastery = ConceptFeatureExtractor._get_previous_mastery_score(
                supabase_client, user_id, concept
            )
            
            # Calculate efficiency metric
            time_efficiency_ratio = ConceptFeatureExtractor._calculate_time_efficiency(
                time_spent, is_correct
            )
            
            # Compile feature dict
            features = {
                'is_correct': float(is_correct),
                'time_spent': float(min(time_spent, 300)),  # Cap at 5 minutes
                'quiz_difficulty_encoded': float(quiz_difficulty_encoded),
                'attempt_number': float(min(attempt_number, 10)),  # Cap at 10
                'quiz_score': float(quiz_score / 100),  # Normalize to 0-1
                'video_completion_percentage': float(video_completion_percentage / 100),  # Normalize
                'days_since_last_attempt': float(min(days_since_last_attempt, 90)),  # Cap at 90 days
                'previous_mastery_score': float(previous_mastery),
                'question_difficulty_factor': float(question_difficulty_factor),
                'time_efficiency_ratio': float(time_efficiency_ratio)
            }
            
            return features
            
        except Exception as e:
            logger.error(f"Error extracting features for concept {concept}: {str(e)}")
            return None
    
    @staticmethod
    def _get_video_completion(supabase_client, user_id: str, video_id: str) -> float:
        """
        Query watch_history to get video completion percentage.
        
        Returns:
            Completion percentage (0-100)
        """
        try:
            response = supabase_client.table('watch_history').select(
                'completion_percentage'
            ).eq('user_id', user_id).eq('video_id', video_id).order(
                'started_at', desc=True
            ).limit(1).execute()
            
            if response.data and len(response.data) > 0:
                return float(response.data[0].get('completion_percentage', 100))
            return 100.0  # Default to completed
            
        except Exception as e:
            logger.warning(f"Could not get video completion: {str(e)}")
            return 100.0
    
    @staticmethod
    def _get_days_since_last_concept_attempt(supabase_client, user_id: str, concept: str) -> float:
        """
        Query user_concept_progress to find last attempt date for this concept.
        
        Returns:
            Days since last attempt (0 if first attempt)
        """
        try:
            response = supabase_client.table('user_concept_progress').select(
                'last_updated'
            ).eq('user_id', user_id).ilike('concept', f'%{concept}%').order(
                'last_updated', desc=True
            ).limit(1).execute()
            
            if response.data and len(response.data) > 0:
                last_date = response.data[0]['last_updated']
                if isinstance(last_date, str):
                    last_date = datetime.fromisoformat(last_date.replace('Z', '+00:00'))
                days_ago = (datetime.now(last_date.tzinfo) - last_date).days
                return float(max(days_ago, 0))
            
            return 0.0  # First attempt
            
        except Exception as e:
            logger.warning(f"Could not get days since last attempt: {str(e)}")
            return 0.0
    
    @staticmethod
    def _get_previous_mastery_score(supabase_client, user_id: str, concept: str) -> float:
        """
        Query user_concept_progress to get previous mastery score.
        
        Returns:
            Previous mastery score (0-1) or 0 if no previous attempt
        """
        try:
            response = supabase_client.table('user_concept_progress').select(
                'mastery_score'
            ).eq('user_id', user_id).ilike('concept', f'%{concept}%').limit(1).execute()
            
            if response.data and len(response.data) > 0:
                return float(response.data[0]['mastery_score'])
            
            return 0.0  # No previous attempt
            
        except Exception as e:
            logger.warning(f"Could not get previous mastery score: {str(e)}")
            return 0.0
    
    @staticmethod
    def _estimate_question_difficulty(question: Dict) -> float:
        """
        Estimate question difficulty from question structure.
        
        Heuristics:
        - Longer questions = slightly harder
        - More options = harder
        - Specific domain language = harder
        
        Returns:
            Difficulty factor (0.5 to 1.5)
        """
        try:
            text_length = len(question.get('text', ''))
            num_options = len(question.get('options', []))
            
            # Base difficulty
            difficulty = 1.0
            
            # Longer text = harder
            if text_length > 200:
                difficulty += 0.1
            
            # More options = harder
            if num_options > 4:
                difficulty += 0.1
            
            # Tags indicating domain complexity
            concepts = question.get('concept_tags', [])
            hard_concepts = {'calculus', 'matrix', 'distributed', 'async', 'blockchain'}
            if any(c in ' '.join(concepts).lower() for c in hard_concepts):
                difficulty += 0.2
            
            return np.clip(difficulty, 0.5, 1.5)
            
        except Exception:
            return 1.0
    
    @staticmethod
    def _calculate_time_efficiency(time_spent: float, is_correct: bool) -> float:
        """
        Calculate efficiency ratio (correct answers solved quickly are efficient).
        
        Time Efficiency = 100 / time_spent
        Penalty if incorrect.
        
        Returns:
            Efficiency ratio (0-10)
        """
        if time_spent <= 0:
            return 5.0
        
        efficiency = 100 / min(time_spent, 300)
        
        # Penalty for incorrect answers
        if not is_correct:
            efficiency *= 0.7
        
        return np.clip(efficiency, 0.0, 10.0)


class ConceptLearningStateClassifier:
    """
    Classify concept learning state based on mastery score.
    
    States:
      - WEAK (< 0.4): User struggles, needs intervention
      - LEARNING (0.4-0.7): User making progress
      - MASTERED (> 0.7): User demonstrates competency
    """
    
    THRESHOLDS = {
        'WEAK': 0.4,
        'LEARNING': 0.7,
        'MASTERED': 1.0
    }
    
    @staticmethod
    def classify(mastery_score: float, confidence_score: Optional[float] = None) -> str:
        """
        Classify learning state from mastery score.
        
        Args:
            mastery_score: Score from 0.0 to 1.0
            confidence_score: Optional confidence (for future enhancement)
        
        Returns:
            One of: 'WEAK', 'LEARNING', 'MASTERED'
        """
        if mastery_score < ConceptLearningStateClassifier.THRESHOLDS['WEAK']:
            return 'WEAK'
        elif mastery_score < ConceptLearningStateClassifier.THRESHOLDS['LEARNING']:
            return 'LEARNING'
        else:
            return 'MASTERED'
    
    @staticmethod
    def get_learning_velocity(
        previous_mastery: float,
        current_mastery: float,
        days_elapsed: float
    ) -> float:
        """
        Calculate learning velocity (rate of mastery improvement).
        
        Returns:
            Velocity as points per day (-0.5 to 0.5 typical)
            Positive = improving, Negative = declining
        """
        if days_elapsed <= 0:
            return 0.0
        
        velocity = (current_mastery - previous_mastery) / days_elapsed
        return np.clip(velocity, -1.0, 1.0)
    
    @staticmethod
    def estimate_mastery_eta(
        current_mastery: float,
        learning_velocity: float,
        target_mastery: float = 0.7
    ) -> Optional[int]:
        """
        Estimate days until user reaches target mastery.
        
        Returns:
            Days needed (or None if target already reached or velocity is declining)
        """
        if current_mastery >= target_mastery:
            return 0
        
        if learning_velocity <= 0:
            return None  # Not making progress
        
        days_needed = (target_mastery - current_mastery) / learning_velocity
        return int(max(days_needed, 1))
