from fastapi import APIRouter, Depends, HTTPException, status
from app.core.security import get_current_user
from app.models.quiz import QuizCreate, QuizSubmission, QuizResult, QuizAnalytics
from app.services.quiz_generator import quiz_generator
from app.ml.xgb_predictor import analyzer
from app.core.database import supabase
from app.services.progress_tracking_service import get_progress_tracker
from datetime import datetime
import logging
import uuid

logger = logging.getLogger(__name__)

router = APIRouter()

async def get_profile_id(user_id: str) -> str:
    """Convert auth user_id to profile ID"""
    from app.db.crud_users import get_user_profile_by_id
    profile = await get_user_profile_by_id(user_id)
    if not profile:
        raise HTTPException(status_code=404, detail="User profile not found")
    response = supabase.table("user_profiles").select("id").eq("user_id", user_id).single().execute()
    if response.data:
        return response.data['id']
    raise HTTPException(status_code=404, detail="User profile ID not found")


@router.post("/generate/{video_id}")
async def generate_quiz_for_video(
    video_id: str,
    num_questions: int = 5,
    current_user: str = Depends(get_current_user),
):
    """
    Generate a quiz for a video using DeepSeek API
    
    Args:
        video_id: Video UUID
        num_questions: Number of questions (default: 5, max: 10)
    """
    try:
        # Validate num_questions
        if num_questions < 3 or num_questions > 10:
            raise HTTPException(status_code=400, detail="num_questions must be between 3 and 10")
        
        # Get video details
        video_response = supabase.table("videos").select("*").eq("id", video_id).single().execute()
        
        if not video_response.data:
            raise HTTPException(status_code=404, detail="Video not found")
        
        video = video_response.data
        
        # Generate quiz using DeepSeek
        questions = await quiz_generator.generate_quiz(
            video_title=video.get("title", ""),
            video_category=video.get("category", "General"),
            video_topic=video.get("topic", ""),
            video_description=video.get("description", ""),
            num_questions=num_questions,
            difficulty=video.get("difficulty", "intermediate")
        )
        
        # Save quiz to database
        quiz_id = str(uuid.uuid4())
        quiz_data = {
            "id": quiz_id,
            "video_id": video_id,
            "questions": questions,
            "created_at": datetime.utcnow().isoformat()
        }
        
        # Add optional fields if they exist in schema
        try:
            quiz_data["difficulty"] = video.get("difficulty", "intermediate")
            quiz_data["topic"] = video.get("topic") or video.get("category")
        except:
            pass  # Skip if columns don't exist
        
        try:
            supabase.table("quizzes").insert(quiz_data).execute()
            logger.info(f"Quiz saved to database: {quiz_id}")
        except Exception as db_error:
            logger.warning(f"Failed to save quiz to database: {db_error}")
            # Continue anyway - we have the questions in memory
        
        logger.info(f"Quiz generated for video {video_id}: {quiz_id}")
        
        return {
            "quiz_id": quiz_id,
            "video_id": video_id,
            "questions": questions,
            "num_questions": len(questions)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating quiz: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/video/{video_id}")
async def get_quiz_by_video(
    video_id: str,
    current_user: str = Depends(get_current_user),
):
    """Get quiz by video ID (without correct answers)"""
    try:
        response = supabase.table("quizzes").select("*").eq("video_id", video_id).execute()
        
        if not response.data or len(response.data) == 0:
            raise HTTPException(status_code=404, detail="Quiz not found for this video")
        
        # Get the most recent quiz for this video
        quiz = response.data[0]
        
        # Remove correct answers from response
        questions_without_answers = []
        for q in quiz["questions"]:
            questions_without_answers.append({
                "id": q.get("id", str(uuid.uuid4())),
                "question": q["text"],
                "options": q["options"],
                "concept": q.get("concept"),
                "explanation": q.get("explanation", "")
            })
        
        return {
            "id": quiz["id"],
            "videoId": quiz["video_id"],
            "questions": questions_without_answers,
            "difficulty": quiz.get("difficulty", "intermediate")
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching quiz by video: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{quiz_id}")
async def get_quiz(
    quiz_id: str,
    current_user: str = Depends(get_current_user),
):
    """Get quiz by ID (without correct answers)"""
    try:
        response = supabase.table("quizzes").select("*").eq("id", quiz_id).single().execute()
        
        if not response.data:
            raise HTTPException(status_code=404, detail="Quiz not found")
        
        quiz = response.data
        
        # Remove correct answers from response
        questions_without_answers = []
        for q in quiz["questions"]:
            questions_without_answers.append({
                "id": q.get("id", str(uuid.uuid4())),
                "question": q["text"],
                "options": q["options"],
                "concept": q.get("concept"),
                "explanation": q.get("explanation", "")
            })
        
        return {
            "id": quiz["id"],
            "videoId": quiz["video_id"],
            "questions": questions_without_answers,
            "difficulty": quiz.get("difficulty", "intermediate")
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching quiz: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/submit")
async def submit_quiz(
    submission: QuizSubmission,
    current_user: str = Depends(get_current_user),
):
    """
    Submit quiz answers and get results with XGBoost performance prediction
    """
    try:
        profile_id = await get_profile_id(current_user)
        
        # Get quiz
        quiz_response = supabase.table("quizzes").select("*").eq("id", submission.quiz_id).single().execute()
        
        if not quiz_response.data:
            raise HTTPException(status_code=404, detail="Quiz not found")
        
        quiz = quiz_response.data
        questions = quiz["questions"]
        
        # Get video info for topic
        video_response = supabase.table("videos").select("category, topic").eq("id", quiz["video_id"]).single().execute()
        topic = video_response.data.get("topic") or video_response.data.get("category") if video_response.data else "General"
        
        # Calculate score
        correct_count = 0
        for i, user_answer in enumerate(submission.answers):
            if i < len(questions) and user_answer == questions[i]["correctAnswer"]:
                correct_count += 1
        
        score = (correct_count / len(questions)) * 100 if questions else 0
        
        # Determine performance level
        if score >= 85:
            performance_level = "excellent"
        elif score >= 70:
            performance_level = "good"
        elif score >= 55:
            performance_level = "average"
        else:
            performance_level = "needs_improvement"
        
        # Check if user has taken this quiz before
        previous_attempts = supabase.table("quiz_results")\
            .select("attempt_number")\
            .eq("quiz_id", submission.quiz_id)\
            .eq("user_id", profile_id)\
            .execute()
        
        attempt_number = len(previous_attempts.data) + 1 if previous_attempts.data else 1
        
        # Save result with progress tracking fields
        result_id = str(uuid.uuid4())
        result_data = {
            "id": result_id,
            "quiz_id": submission.quiz_id,
            "user_id": profile_id,
            "score": score,
            "correct_answers": correct_count,
            "total_questions": len(questions),
            "time_taken": submission.time_taken,
            "answers": submission.answers,
            "topic": topic,
            "difficulty": quiz.get("difficulty", "intermediate"),
            "attempt_number": attempt_number,
            "performance_level": performance_level,
            "created_at": datetime.utcnow().isoformat()
        }
        
        insert_response = supabase.table("quiz_results").insert(result_data).execute()
        if getattr(insert_response, "error", None):
            logger.error(f"Quiz result insert error: {insert_response.error}")
            raise HTTPException(status_code=500, detail="Failed to save quiz result")

        # Update concept progress after quiz submission (non-blocking)
        try:
            tracker = get_progress_tracker(supabase)

            # Build question answers payload
            per_question_time = submission.time_taken / len(questions) if questions else 0
            question_answers = []
            for i, q in enumerate(questions):
                selected_answer = submission.answers[i] if i < len(submission.answers) else -1
                question_answers.append({
                    "question_id": q.get("id", f"q{i+1}"),
                    "selected_answer": selected_answer,
                    "is_correct": selected_answer == q.get("correctAnswer"),
                    "time_spent": per_question_time
                })

            quiz_result_payload = {
                "score": score,
                "difficulty": quiz.get("difficulty", "intermediate"),
                "attempt_number": attempt_number
            }

            await tracker.update_progress_from_quiz_submission(
                user_id=profile_id,
                quiz_id=submission.quiz_id,
                video_id=quiz.get("video_id"),
                question_answers=question_answers,
                quiz_data=quiz,
                quiz_result=quiz_result_payload,
                topic=topic
            )
        except Exception as progress_error:
            logger.warning(f"Progress update failed: {progress_error}")
        
        # Return detailed results
        detailed_results = []
        for i, q in enumerate(questions):
            user_answer = submission.answers[i] if i < len(submission.answers) else -1
            is_correct = user_answer == q["correctAnswer"]
            
            detailed_results.append({
                "question": q["text"],
                "your_answer": q["options"][user_answer] if 0 <= user_answer < len(q["options"]) else "Not answered",
                "correct_answer": q["options"][q["correctAnswer"]],
                "is_correct": is_correct,
                "explanation": q["explanation"]
            })
        
        logger.info(f"Quiz submitted by user {profile_id}: {score}%")
        
        return {
            "result_id": result_id,
            "score": score,
            "correct_answers": correct_count,
            "total_questions": len(questions),
            "time_taken": submission.time_taken,
            "detailed_results": detailed_results
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error submitting quiz: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/analytics/performance")
async def get_performance_analytics(
    current_user: str = Depends(get_current_user),
):
    """
    Get XGBoost performance prediction and visualization
    """
    try:
        profile_id = await get_profile_id(current_user)
        
        # Get user's quiz history
        results_response = supabase.table("quiz_results")\
            .select("*")\
            .eq("user_id", profile_id)\
            .order("created_at", desc=False)\
            .execute()
        
        if not results_response.data or len(results_response.data) == 0:
            raise HTTPException(status_code=404, detail="No quiz history found")
        
        results = results_response.data
        
        # Extract features for prediction
        latest_result = results[-1]
        avg_time_per_question = latest_result["time_taken"] / latest_result["total_questions"] if latest_result["total_questions"] > 0 else 60
        
        # Count attempts for this quiz
        quiz_attempts = len([r for r in results if r["quiz_id"] == latest_result["quiz_id"]])
        
        # Days since last quiz (simplified to 0 for now)
        days_since_last = 0
        
        # Get difficulty (1=easy, 2=medium, 3=hard)
        difficulty_map = {"beginner": 1, "intermediate": 2, "advanced": 3}
        quiz_response = supabase.table("quizzes").select("difficulty").eq("id", latest_result["quiz_id"]).single().execute()
        difficulty = difficulty_map.get(quiz_response.data.get("difficulty", "intermediate"), 2) if quiz_response.data else 2
        
        # Features: [quiz_score, time_per_question, attempts, days_since_last, difficulty]
        user_features = [
            latest_result["score"],
            avg_time_per_question,
            quiz_attempts,
            days_since_last,
            difficulty
        ]
        
        # Get prediction
        prediction = analyzer.predict_next_score(user_features)
        
        # Generate visualizations
        user_scores = [r["score"] for r in results]
        histogram = analyzer.generate_histogram(user_scores, prediction["predicted_score"])
        
        # Generate progress chart if enough history
        progress_chart = None
        if len(results) >= 2:
            quiz_history = [{"score": r["score"], "date": r["created_at"]} for r in results]
            progress_chart = analyzer.generate_progress_chart(quiz_history)
        
        return {
            **prediction,
            "histogram_base64": histogram,
            "progress_chart_base64": progress_chart,
            "total_quizzes": len(results),
            "average_score": sum(user_scores) / len(user_scores),
            "latest_score": latest_result["score"]
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting analytics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history")
async def get_quiz_history(
    current_user: str = Depends(get_current_user),
    limit: int = 10
):
    """Get user's quiz history"""
    try:
        profile_id = await get_profile_id(current_user)
        
        response = supabase.table("quiz_results")\
            .select("*")\
            .eq("user_id", profile_id)\
            .order("created_at", desc=True)\
            .limit(limit)\
            .execute()
        
        return {
            "results": response.data or [],
            "count": len(response.data) if response.data else 0
        }
        
    except Exception as e:
        logger.error(f"Error fetching quiz history: {e}")
        raise HTTPException(status_code=500, detail=str(e))
