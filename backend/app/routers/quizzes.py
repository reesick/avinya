"""
EduTube Quizzes Router
Section 5.4 from EDUTUBE_PROJECT_DOCUMENTATION.md
"""
from fastapi import APIRouter, HTTPException, status, Depends
from typing import Dict, List
from app.models.quiz import QuizResponse, QuizSubmission, QuizResult, QuizQuestion
from app.core.security import get_current_user
from app.db.queries import get_quiz_by_video, save_quiz_result
from app.db.crud_users import get_user_profile, update_skill_level
from app.db.crud_interactions import update_interaction_quiz_score

router = APIRouter()


@router.get("/{video_id}", response_model=QuizResponse)
async def get_quiz(video_id: str):
    """
    GET /quiz/{video_id}
    Section 5.4 - Get Quiz for Video
    """
    quiz = await get_quiz_by_video(video_id)
    
    if not quiz:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Quiz not found for this video"
        )
    
    # Remove correct answers from response
    questions = []
    for q in quiz["questions"]:
        questions.append(QuizQuestion(
            question_id=q["question_id"],
            text=q["text"],
            options=q["options"],
            topic=q["topic"]
            # correct_answer is NOT included
        ))
    
    return QuizResponse(
        quiz_id=quiz["id"],
        video_id=quiz["video_id"],
        questions=questions
    )


@router.post("/submit", response_model=QuizResult)
async def submit_quiz(
    submission: QuizSubmission,
    current_user: str = Depends(get_current_user)
):
    """
    POST /quiz/submit
    Section 5.4 - Submit Quiz Answers
    """
    # Get quiz with correct answers
    quiz = await get_quiz_by_video(submission.video_id)
    
    if not quiz:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Quiz not found"
        )
    
    # Get user profile
    profile = await get_user_profile(submission.user_id)
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Build answer lookup
    answer_lookup = {a.question_id: a.selected for a in submission.answers}
    
    # Score quiz by topic
    topic_correct: Dict[str, int] = {}
    topic_total: Dict[str, int] = {}
    correct_count = 0
    total_questions = len(quiz["questions"])
    
    for q in quiz["questions"]:
        topic = q["topic"]
        topic_total[topic] = topic_total.get(topic, 0) + 1
        
        user_answer = answer_lookup.get(q["question_id"])
        if user_answer == q["correct_answer"]:
            correct_count += 1
            topic_correct[topic] = topic_correct.get(topic, 0) + 1
    
    # Calculate topic scores
    topic_scores = {}
    weak_topics = []
    
    for topic, total in topic_total.items():
        correct = topic_correct.get(topic, 0)
        score = correct / total if total > 0 else 0
        topic_scores[topic] = round(score, 2)
        
        # Weak topic threshold: < 70%
        if score < 0.7:
            weak_topics.append(topic)
        
        # Update user skill level for this topic
        await update_skill_level(submission.user_id, topic, score)
    
    # Calculate overall score
    overall_score = correct_count / total_questions if total_questions > 0 else 0
    
    # Save quiz result
    result_data = {
        "user_id": profile["id"],
        "video_id": submission.video_id,
        "quiz_id": submission.quiz_id,
        "score": round(overall_score, 2),
        "total_questions": total_questions,
        "correct_answers": correct_count,
        "weak_topics": weak_topics,
        "topic_scores": topic_scores
    }
    
    await save_quiz_result(result_data)
    
    # Update interaction with quiz score
    await update_interaction_quiz_score(profile["id"], submission.video_id, overall_score)
    
    return QuizResult(
        score=round(overall_score, 2),
        total_questions=total_questions,
        correct_answers=correct_count,
        weak_topics=weak_topics,
        topic_scores=topic_scores
    )
