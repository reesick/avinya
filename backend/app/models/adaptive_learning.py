"""
Pydantic Models for Adaptive Learning System

Schemas for:
- Concept progress tracking
- Progress summaries
- Adaptive recommendations
- Learning analytics
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from datetime import datetime


# ============================================================================
# CONCEPT PROGRESS MODELS
# ============================================================================

class ConceptProgressUpdate(BaseModel):
    """Single concept progress record."""
    topic: str = Field(..., description="Subject topic")
    concept: str = Field(..., description="Specific concept name")
    mastery_score: float = Field(..., ge=0.0, le=1.0, description="Mastery level 0-1")
    learning_state: str = Field(..., description="WEAK/LEARNING/MASTERED")
    learning_velocity: float = Field(default=0.0, description="Rate of improvement (points/day)")
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Prediction confidence")
    total_attempts: int = Field(default=1, description="Total quiz attempts for this concept")
    correct_attempts: int = Field(default=0, description="Correct attempts")
    feature_importance: Optional[Dict[str, float]] = Field(None, description="XGBoost feature weights")


class ConceptProgressSummary(BaseModel):
    """Summary of user's learning progress."""
    topic: str
    concept: str
    mastery_score: float
    learning_state: str
    learning_velocity: float
    total_attempts: int
    last_updated: datetime


class WeakConcept(BaseModel):
    """Concept user needs help with."""
    concept: str
    mastery_score: float
    total_attempts: int
    learning_velocity: float
    time_to_mastery_days: Optional[int] = Field(None, description="Estimated days to reach 70% mastery")


class LearningConcept(BaseModel):
    """Concept user is actively learning."""
    concept: str
    mastery_score: float
    learning_velocity: float
    accuracy: float
    next_milestone_percentage: int


class MasteredConcept(BaseModel):
    """Concept user has mastered."""
    concept: str
    mastery_score: float
    total_attempts: int
    mastery_date: datetime


class ProgressSummaryResponse(BaseModel):
    """Complete progress summary for user."""
    user_id: str
    weak_concepts: List[WeakConcept] = Field(default_factory=list)
    learning_concepts: List[LearningConcept] = Field(default_factory=list)
    mastered_concepts: List[MasteredConcept] = Field(default_factory=list)
    
    # Aggregated metrics
    total_concepts_tracked: int
    average_mastery: float = Field(ge=0.0, le=1.0)
    average_learning_velocity: float
    overall_accuracy: float = Field(ge=0.0, le=1.0)
    total_quiz_attempts: int
    
    # Recommendations
    recommendations: List[str] = Field(default_factory=list)
    
    # Timestamps
    generated_at: datetime = Field(default_factory=datetime.utcnow)


# ============================================================================
# ADAPTIVE RECOMMENDATION MODELS
# ============================================================================

class TargetConcept(BaseModel):
    """Concept that a recommended video teaches."""
    concept: str
    mastery_score: float
    learning_state: str


class RecommendedVideo(BaseModel):
    """Video recommendation with scoring breakdown."""
    id: str = Field(..., description="Video UUID")
    title: str
    description: Optional[str]
    category: str
    topic: str
    duration: int = Field(..., description="Duration in seconds")
    youtube_id: Optional[str]
    thumbnail_url: Optional[str]
    
    # Adaptive scoring breakdown
    interest_score: float = Field(ge=0.0, le=1.0, description="How much user is interested")
    progress_need_score: float = Field(ge=0.0, le=1.0, description="How relevant to weak concepts")
    collaborative_score: float = Field(ge=0.0, le=1.0, description="Popularity among similar users")
    exploration_score: float = Field(ge=0.0, le=1.0, description="Novelty for user")
    
    # Final combined score
    final_score: float = Field(ge=0.0, le=1.0, description="Weighted combination of all scores")
    
    # Concept targeting
    target_concepts: List[TargetConcept] = Field(default_factory=list, description="Concepts this video teaches")
    
    # Why this video is recommended
    recommendation_reason: Optional[str] = Field(None, description="Explanation for user")


class AdaptiveRecommendationsResponse(BaseModel):
    """Response from adaptive recommendations endpoint."""
    user_id: str
    recommendations: List[RecommendedVideo]
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    note: str = Field(default="Recommendations adapted to your learning progress")


# ============================================================================
# QUIZ-BASED PROGRESS UPDATE MODELS
# ============================================================================

class QuestionAnswer(BaseModel):
    """User's answer to a quiz question."""
    question_id: str
    selected_answer: int
    is_correct: bool
    time_spent: float = Field(..., description="Seconds spent on question")
    explanation: Optional[str]


class QuizProgressUpdate(BaseModel):
    """Data needed to update progress from quiz submission."""
    quiz_id: str
    video_id: str
    topic: str
    question_answers: List[QuestionAnswer]
    quiz_data: Dict = Field(..., description="Full quiz object with questions and concept_tags")
    quiz_result: Dict = Field(..., description="Quiz result with score, difficulty, attempt_number")


class ProgressUpdateResponse(BaseModel):
    """Response from progress update endpoint."""
    success: bool
    updated_concepts: List[ConceptProgressUpdate] = Field(default_factory=list)
    summary: str
    user_progress_summary: Optional[ProgressSummaryResponse] = None


# ============================================================================
# CONCEPT MAPPING MODELS
# ============================================================================

class ConceptPrerequisite(BaseModel):
    """Prerequisite concept."""
    concept: str
    dependency_strength: float = Field(ge=0.0, le=1.0, description="1.0=must know, 0.5=helpful")


class ConceptTopicMapping(BaseModel):
    """Mapping of concept to videos and difficulty levels."""
    concept: str
    topic: str
    video_ids: List[str] = Field(default_factory=list)
    beginner_video_ids: List[str] = Field(default_factory=list)
    intermediate_video_ids: List[str] = Field(default_factory=list)
    advanced_video_ids: List[str] = Field(default_factory=list)
    prerequisite_concepts: List[ConceptPrerequisite] = Field(default_factory=list)
    next_concepts: List[str] = Field(default_factory=list)
    description: Optional[str]


# ============================================================================
# ANALYTICS MODELS
# ============================================================================

class LearningVelocityMetric(BaseModel):
    """Metric for learning velocity."""
    concept: str
    topic: str
    velocity_per_day: float = Field(description="Mastery points gained per day")
    direction: str = Field(description="IMPROVING/STABLE/DECLINING")
    last_7_days: float = Field(description="Velocity last week")
    trend: str = Field(description="ACCELERATING/STEADY/DECELERATING")


class TopicMasteryBreakdown(BaseModel):
    """Breakdown of mastery by topic."""
    topic: str
    total_concepts: int
    mastered: int
    learning: int
    weak: int
    average_mastery: float
    velocity: float


class LearningAnalytics(BaseModel):
    """Comprehensive learning analytics for user."""
    user_id: str
    
    # Overall metrics
    total_concepts_tracked: int
    overall_mastery: float
    overall_accuracy: float
    
    # By topic
    topics: List[TopicMasteryBreakdown]
    
    # Velocity
    learning_velocities: List[LearningVelocityMetric]
    
    # Predictions
    predicted_mastery_in_7_days: float
    predicted_mastery_in_30_days: float
    
    # Recommendations
    next_focus_areas: List[str]
    
    generated_at: datetime = Field(default_factory=datetime.utcnow)


# ============================================================================
# ERROR MODELS
# ============================================================================

class ErrorResponse(BaseModel):
    """Standard error response."""
    error: str
    detail: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
