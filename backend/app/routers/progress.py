from fastapi import APIRouter, Depends, HTTPException
from app.core.security import get_current_user
from app.core.database import supabase
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


async def resolve_profile_id(user_id: str) -> str:
    """Get profile ID from user_id"""
    response = supabase.table("user_profiles").select("id").eq("user_id", user_id).single().execute()
    if response.data:
        return response.data["id"]
    raise HTTPException(status_code=404, detail="User profile not found")


@router.get("/overview")
async def get_progress_overview(current_user: str = Depends(get_current_user)):
    """Get comprehensive progress overview for the current user"""
    try:
        profile_id = await resolve_profile_id(current_user)
        
        # Get watch history stats
        watch_response = supabase.table("watch_history").select("*").eq("user_id", profile_id).execute()
        watch_history = watch_response.data or []
        
        # Get quiz results
        quiz_response = supabase.table("quiz_results").select("*").eq("user_id", profile_id).execute()
        quiz_results = quiz_response.data or []
        
        # Get user skills
        skills_response = supabase.table("user_skills").select("*").eq("user_id", profile_id).execute()
        skills = skills_response.data or []
        
        # Get total videos count
        videos_response = supabase.table("videos").select("id", count="exact").execute()
        total_videos = videos_response.count or 0
        
        # Calculate metrics
        total_watch_time = sum(w.get("watch_duration", 0) for w in watch_history) / 3600  # Convert to hours
        completed_videos = len(set(w["video_id"] for w in watch_history if w.get("completion_percentage", 0) >= 80))
        avg_quiz_score = sum(q.get("score", 0) for q in quiz_results) / len(quiz_results) if quiz_results else 0
        
        # Calculate learning streak
        streak = await calculate_learning_streak(profile_id)
        
        return {
            "total_watch_time_hours": round(total_watch_time, 1),
            "completed_videos": completed_videos,
            "total_videos": total_videos,
            "completion_percentage": round((completed_videos / total_videos * 100) if total_videos > 0 else 0, 1),
            "average_quiz_score": round(avg_quiz_score, 1),
            "total_quizzes_taken": len(quiz_results),
            "current_streak_days": streak,
            "skills_count": len(skills),
            "skills": skills,
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching progress overview: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/time-by-topic")
async def get_time_by_topic(current_user: str = Depends(get_current_user)):
    """Get time spent on each topic/category"""
    try:
        profile_id = await resolve_profile_id(current_user)
        
        # Get watch history with video details
        query = """
            SELECT 
                v.category,
                SUM(wh.watch_duration) as total_seconds
            FROM watch_history wh
            JOIN videos v ON wh.video_id = v.id
            WHERE wh.user_id = '{}'
            GROUP BY v.category
            ORDER BY total_seconds DESC
        """.format(profile_id)
        
        # Using raw query via RPC or direct table joins
        watch_response = supabase.table("watch_history").select(
            "watch_duration, videos(category)"
        ).eq("user_id", profile_id).execute()
        
        # Aggregate by category
        category_time = {}
        for record in watch_response.data or []:
            if record.get("videos"):
                category = record["videos"].get("category", "Other")
                duration = record.get("watch_duration", 0)
                category_time[category] = category_time.get(category, 0) + duration
        
        # Convert to hours and format
        result = [
            {
                "topic": category,
                "hours": round(seconds / 3600, 1),
                "percentage": 0  # Will calculate after
            }
            for category, seconds in category_time.items()
        ]
        
        # Calculate percentages
        total_time = sum(item["hours"] for item in result)
        if total_time > 0:
            for item in result:
                item["percentage"] = round((item["hours"] / total_time) * 100, 1)
        
        return sorted(result, key=lambda x: x["hours"], reverse=True)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching time by topic: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/quiz-trend")
async def get_quiz_score_trend(current_user: str = Depends(get_current_user), limit: int = 10):
    """Get quiz score trend over time"""
    try:
        profile_id = await resolve_profile_id(current_user)
        
        quiz_response = supabase.table("quiz_results").select(
            "score, topic, difficulty, created_at"
        ).eq("user_id", profile_id).order(
            "created_at", desc=False
        ).limit(limit).execute()
        
        results = []
        for quiz in quiz_response.data or []:
            results.append({
                "date": quiz.get("created_at", "")[:10],  # YYYY-MM-DD
                "score": quiz.get("score", 0),
                "topic": quiz.get("topic", "Unknown"),
                "difficulty": quiz.get("difficulty", "medium"),
            })
        
        return results
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching quiz trend: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/recent-activity")
async def get_recent_activity(current_user: str = Depends(get_current_user), limit: int = 20):
    """Get recent learning activities"""
    try:
        profile_id = await resolve_profile_id(current_user)
        
        # Get recent watch history
        watch_response = supabase.table("watch_history").select(
            "video_id, watch_duration, completion_percentage, created_at, videos(title, category)"
        ).eq("user_id", profile_id).order(
            "created_at", desc=True
        ).limit(limit).execute()
        
        # Get recent quiz results
        quiz_response = supabase.table("quiz_results").select(
            "score, topic, difficulty, created_at"
        ).eq("user_id", profile_id).order(
            "created_at", desc=True
        ).limit(limit).execute()
        
        activities = []
        
        # Add watch activities
        for watch in watch_response.data or []:
            video_info = watch.get("videos", {})
            activities.append({
                "type": "video_watch",
                "title": video_info.get("title", "Unknown Video"),
                "category": video_info.get("category", "Other"),
                "completion": watch.get("completion_percentage", 0),
                "timestamp": watch.get("created_at", ""),
            })
        
        # Add quiz activities
        for quiz in quiz_response.data or []:
            activities.append({
                "type": "quiz_completed",
                "title": f"{quiz.get('topic', 'Unknown')} Quiz",
                "score": quiz.get("score", 0),
                "difficulty": quiz.get("difficulty", "medium"),
                "timestamp": quiz.get("created_at", ""),
            })
        
        # Sort by timestamp
        activities.sort(key=lambda x: x["timestamp"], reverse=True)
        
        return activities[:limit]
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching recent activity: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/skill-progress")
async def get_skill_progress(current_user: str = Depends(get_current_user)):
    """Get skill proficiency progress"""
    try:
        profile_id = await resolve_profile_id(current_user)
        
        skills_response = supabase.table("user_skills").select(
            "skill_name, proficiency_level, updated_at"
        ).eq("user_id", profile_id).order(
            "proficiency_level", desc=True
        ).execute()
        
        return [
            {
                "skill": skill.get("skill_name", ""),
                "proficiency": round(skill.get("proficiency_level", 0) * 100, 1),
                "last_updated": skill.get("updated_at", ""),
            }
            for skill in skills_response.data or []
        ]
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching skill progress: {e}")
        raise HTTPException(status_code=500, detail=str(e))


async def calculate_learning_streak(profile_id: str) -> int:
    """Calculate consecutive days of learning activity"""
    try:
        # Get all activity dates from watch history and quiz results
        watch_response = supabase.table("watch_history").select(
            "created_at"
        ).eq("user_id", profile_id).execute()
        
        quiz_response = supabase.table("quiz_results").select(
            "created_at"
        ).eq("user_id", profile_id).execute()
        
        # Get unique dates
        activity_dates = set()
        for watch in watch_response.data or []:
            if watch.get("created_at"):
                activity_dates.add(watch["created_at"][:10])
        
        for quiz in quiz_response.data or []:
            if quiz.get("created_at"):
                activity_dates.add(quiz["created_at"][:10])
        
        if not activity_dates:
            return 0
        
        # Sort dates and calculate streak
        sorted_dates = sorted([datetime.strptime(d, "%Y-%m-%d") for d in activity_dates], reverse=True)
        
        streak = 0
        today = datetime.now().date()
        
        for i, date in enumerate(sorted_dates):
            expected_date = today - timedelta(days=i)
            if date.date() == expected_date:
                streak += 1
            else:
                break
        
        return streak
    except Exception as e:
        logger.error(f"Error calculating streak: {e}")
        return 0
