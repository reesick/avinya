"""
FastAPI Router for Adaptive Learning Endpoints

Endpoints:
1. POST /progress/update
   - Triggered on quiz submission
   - Updates user_concept_progress using XGBoost

2. GET /progress/summary
   - Returns weak concepts, learning concepts, mastered concepts
   - Includes learning velocity and recommendations

3. GET /recommendations/adaptive
   - Returns videos ordered by final_score
   - Content changes dynamically based on progress
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import JSONResponse
import logging
from typing import Optional

from app.core.security import get_current_user
from app.core.database import supabase
from app.models.adaptive_learning import (
    QuizProgressUpdate,
    ProgressUpdateResponse,
    ProgressSummaryResponse,
    AdaptiveRecommendationsResponse,
    RecommendedVideo,
    TargetConcept
)
from app.services.progress_tracking_service import get_progress_tracker
from app.services.adaptive_recommendations import get_adaptive_recommender
from app.ml.concept_mastery_predictor import initialize_predictor, get_predictor

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/adaptive", tags=["adaptive-learning"])


# ============================================================================
# INITIALIZATION
# ============================================================================

@router.on_event("startup")
async def startup_event():
    """Initialize ML models on startup."""
    try:
        initialize_predictor()
        logger.info("Concept mastery predictor initialized")
    except Exception as e:
        logger.error(f"Failed to initialize predictor: {str(e)}")


# ============================================================================
# ENDPOINT 1: UPDATE PROGRESS FROM QUIZ SUBMISSION
# ============================================================================

@router.post("/progress/update", response_model=ProgressUpdateResponse)
async def update_progress_from_quiz(
    progress_update: QuizProgressUpdate,
    current_user = Depends(get_current_user)
):
    """
    Update user's concept progress based on quiz submission.
    
    Process:
    1. Extract features from each question answered
    2. Run XGBoost prediction for each concept
    3. Update user_concept_progress table
    4. Return summary of changes
    
    Args:
        progress_update: Quiz submission data with questions and answers
        current_user: Authenticated user
    
    Returns:
        ProgressUpdateResponse with updated concepts and summary
    
    Example:
        POST /api/adaptive/progress/update
        {
            "quiz_id": "abc-123",
            "video_id": "def-456",
            "topic": "Python",
            "question_answers": [
                {
                    "question_id": "q1",
                    "selected_answer": 0,
                    "is_correct": true,
                    "time_spent": 25.5
                }
            ],
            "quiz_data": {...},
            "quiz_result": {"score": 85, "difficulty": "intermediate", "attempt_number": 1}
        }
    """
    try:
        logger.info(f"Updating progress for user {current_user['id']} on quiz {progress_update.quiz_id}")
        
        # Get progress tracker
        tracker = get_progress_tracker(supabase)
        
        # Update progress
        update_result = await tracker.update_progress_from_quiz_submission(
            user_id=current_user['id'],
            quiz_id=progress_update.quiz_id,
            video_id=progress_update.video_id,
            question_answers=progress_update.question_answers,
            quiz_data=progress_update.quiz_data,
            quiz_result=progress_update.quiz_result,
            topic=progress_update.topic
        )
        
        if 'error' in update_result:
            raise HTTPException(status_code=400, detail=update_result['error'])
        
        # Get updated summary for user
        summary = await tracker.get_progress_summary(current_user['id'])
        
        # Convert to response model
        updated_concepts = [
            {
                'topic': c['topic'],
                'concept': c['concept'],
                'mastery_score': c['mastery_score'],
                'learning_state': c['learning_state'],
                'learning_velocity': c['learning_velocity'],
                'confidence_score': c['confidence'],
                'feature_importance': c['feature_importance']
            }
            for c in update_result.get('updated_concepts', [])
        ]
        
        return ProgressUpdateResponse(
            success=True,
            updated_concepts=updated_concepts,
            summary=update_result.get('summary', 'Progress updated'),
            user_progress_summary=summary
        )
        
    except Exception as e:
        logger.error(f"Error updating progress: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# ENDPOINT 2: GET PROGRESS SUMMARY
# ============================================================================

@router.get("/progress/summary", response_model=ProgressSummaryResponse)
async def get_progress_summary(
    current_user = Depends(get_current_user)
):
    """
    Get comprehensive summary of user's concept mastery progress.
    
    Returns:
    - Weak concepts (< 0.4 mastery) with time-to-mastery estimates
    - Learning concepts (0.4-0.7 mastery) with current accuracy
    - Mastered concepts (> 0.7 mastery) with dates
    - Aggregate metrics (average mastery, learning velocity, accuracy)
    - Personalized recommendations
    
    Example Response:
        {
            "user_id": "user-123",
            "weak_concepts": [
                {
                    "concept": "Recursion",
                    "mastery_score": 0.35,
                    "total_attempts": 3,
                    "learning_velocity": -0.02,
                    "time_to_mastery_days": null
                }
            ],
            "learning_concepts": [...],
            "mastered_concepts": [...],
            "aggregate": {
                "total_concepts_tracked": 12,
                "average_mastery": 0.56,
                "average_learning_velocity": 0.015,
                "overall_accuracy": 0.72,
                "total_quiz_attempts": 28
            },
            "recommendations": [
                "⚠️ Focus on Recursion, Pointers, Memory Management (3 weak concepts)",
                "📚 Keep practicing: 5 concepts in progress",
                "✅ Great job mastering 4 concepts!"
            ]
        }
    """
    try:
        tracker = get_progress_tracker(supabase)
        summary = await tracker.get_progress_summary(current_user['id'])
        
        if 'error' in summary:
            raise HTTPException(status_code=500, detail=summary['error'])
        
        return summary
        
    except Exception as e:
        logger.error(f"Error getting progress summary: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# ENDPOINT 3: GET ADAPTIVE RECOMMENDATIONS
# ============================================================================

@router.get("/recommendations/adaptive", response_model=AdaptiveRecommendationsResponse)
async def get_adaptive_recommendations(
    limit: int = Query(10, ge=1, le=50, description="Number of recommendations"),
    include_weak_concepts: bool = Query(True, description="Prioritize videos for weak concepts"),
    current_user = Depends(get_current_user)
):
    """
    Get personalized video recommendations adapted to user's learning progress.
    
    Scoring Formula:
        final_score = 0.35 * interest_score +
                      0.40 * progress_need_score +
                      0.15 * collaborative_score +
                      0.10 * exploration_score
    
    Where:
    - interest_score: How well video matches user's interests
    - progress_need_score: How relevant to user's weak concepts
    - collaborative_score: Popularity among similar users
    - exploration_score: Novelty to prevent filter bubbles
    
    Features:
    1. Content difficulty auto-adjusts based on mastery:
       - WEAK concepts → Beginner videos
       - LEARNING concepts → Intermediate videos
       - MASTERED concepts → Advanced + next-topic videos
    
    2. 10% exploration guarantee:
       - Always includes some recommendations from adjacent topics
       - Prevents filter bubbles and enables discovery
    
    3. Weak concept prioritization:
       - If include_weak_concepts=True, shows videos addressing weak areas first
       - Users can learn and improve faster
    
    Example Response:
        {
            "user_id": "user-123",
            "recommendations": [
                {
                    "id": "video-1",
                    "title": "Understanding Recursion",
                    "category": "Python",
                    "topic": "Algorithms",
                    "interest_score": 0.65,
                    "progress_need_score": 0.85,  // User is weak here
                    "collaborative_score": 0.45,
                    "exploration_score": 0.30,
                    "final_score": 0.64,
                    "target_concepts": [
                        {
                            "concept": "Recursion",
                            "mastery_score": 0.35,
                            "learning_state": "WEAK"
                        }
                    ],
                    "recommendation_reason": "Addresses your weak concept: Recursion"
                },
                ...
            ],
            "note": "Recommendations adapted to your learning progress"
        }
    
    Query Parameters:
        - limit: Number of videos (1-50, default 10)
        - include_weak_concepts: Prioritize weak areas (default True)
    """
    try:
        logger.info(f"Getting adaptive recommendations for user {current_user['id']}")
        
        # Get recommender
        recommender = get_adaptive_recommender(supabase)
        
        # Get recommendations
        recommendations = await recommender.get_adaptive_recommendations(
            user_id=current_user['id'],
            limit=limit,
            include_explanation=True
        )
        
        # Convert to response models
        response_recommendations = []
        for rec in recommendations:
            target_concepts = [
                TargetConcept(
                    concept=c['concept'],
                    mastery_score=c['mastery_score'],
                    learning_state=c['learning_state']
                )
                for c in rec.get('target_concepts', [])
            ]
            
            # Generate recommendation reason
            reason = _generate_recommendation_reason(rec)
            
            response_rec = RecommendedVideo(
                id=rec['id'],
                title=rec['title'],
                description=rec.get('description'),
                category=rec['category'],
                topic=rec['topic'],
                duration=rec.get('duration', 0),
                youtube_id=rec.get('youtube_id'),
                thumbnail_url=rec.get('thumbnail_url'),
                interest_score=rec.get('interest_score', 0),
                progress_need_score=rec.get('progress_need_score', 0),
                collaborative_score=rec.get('collaborative_score', 0),
                exploration_score=rec.get('exploration_score', 0),
                final_score=rec.get('final_score', 0),
                target_concepts=target_concepts,
                recommendation_reason=reason
            )
            response_recommendations.append(response_rec)
        
        return AdaptiveRecommendationsResponse(
            user_id=current_user['id'],
            recommendations=response_recommendations
        )
        
    except Exception as e:
        logger.error(f"Error getting adaptive recommendations: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def _generate_recommendation_reason(recommendation: dict) -> str:
    """Generate human-readable explanation for recommendation."""
    reasons = []
    
    # Check progress need score (if high, addresses weak concepts)
    if recommendation.get('progress_need_score', 0) > 0.7:
        weak_concepts = [c['concept'] for c in recommendation.get('target_concepts', [])]
        if weak_concepts:
            reasons.append(f"Addresses your weak concept{'s' if len(weak_concepts) > 1 else ''}: {', '.join(weak_concepts[:2])}")
    
    # Check interest score
    if recommendation.get('interest_score', 0) > 0.7:
        reasons.append("Matches your interests")
    
    # Check collaborative score (popular with similar users)
    if recommendation.get('collaborative_score', 0) > 0.7:
        reasons.append("Popular with users like you")
    
    # Check exploration score (new topic)
    if recommendation.get('exploration_score', 0) > 0.7:
        reasons.append("Explore new topic")
    
    if not reasons:
        reasons.append("Recommended based on your learning goals")
    
    return " • ".join(reasons)


# ============================================================================
# HEALTH CHECK
# ============================================================================

@router.get("/health")
async def health_check():
    """Health check endpoint."""
    try:
        predictor = get_predictor()
        predictor_status = "ready" if predictor.is_trained else "training"
    except Exception as e:
        predictor_status = f"error: {str(e)}"
    
    return {
        "status": "healthy",
        "predictor": predictor_status
    }
