from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class QuizQuestion(BaseModel):
    text: str
    options: List[str]
    correctAnswer: int
    explanation: str
    concept: Optional[str] = None

class QuizCreate(BaseModel):
    video_id: str
    questions: List[QuizQuestion]
    difficulty: str = "intermediate"

class QuizSubmission(BaseModel):
    quiz_id: str
    answers: List[int]  # User's selected answer indices
    time_taken: int  # Total time in seconds

class QuizResult(BaseModel):
    quiz_id: str
    user_id: str
    score: float  # Percentage (0-100)
    correct_answers: int
    total_questions: int
    time_taken: int
    answers: List[int]
    created_at: Optional[datetime] = None

class QuizAnalytics(BaseModel):
    predicted_next_score: float
    confidence_interval: List[float]
    performance_category: str
    recommendation: str
    histogram_base64: Optional[str] = None
    progress_chart_base64: Optional[str] = None
