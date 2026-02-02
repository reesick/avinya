"""
EduTube Quiz Models
Section 7.2 from EDUTUBE_PROJECT_DOCUMENTATION.md
"""
from pydantic import BaseModel
from typing import List, Dict, Optional
from datetime import datetime


class QuizQuestion(BaseModel):
    """Single quiz question model"""
    question_id: int
    text: str
    options: List[str]
    topic: str
    correct_answer: Optional[str] = None  # Hidden from client in GET responses


class QuizResponse(BaseModel):
    """
    Response model for quiz
    GET /quiz/{video_id} - Section 5.4
    """
    quiz_id: str
    video_id: str
    questions: List[QuizQuestion]


class QuizAnswer(BaseModel):
    """Single answer submission"""
    question_id: int
    selected: str


class QuizSubmission(BaseModel):
    """
    Request model for quiz submission
    POST /quiz/submit - Section 5.4
    """
    user_id: str
    video_id: str
    quiz_id: str
    answers: List[QuizAnswer]


class QuizResult(BaseModel):
    """
    Response model for quiz result
    POST /quiz/submit - Section 5.4
    """
    score: float
    total_questions: int
    correct_answers: int
    weak_topics: List[str]  # topics where score < 70%
    topic_scores: Dict[str, float]  # {"variables": 1.0, "loops": 0.5}


class QuizCreate(BaseModel):
    """Create a new quiz for a video"""
    video_id: str
    questions: List[Dict]  # JSONB format
