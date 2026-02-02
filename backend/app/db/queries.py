"""
EduTube Additional SQL Queries
"""
from typing import List, Optional
from app.core.database import supabase


# ==================== QUIZ CRUD ====================

async def get_quiz_by_video(video_id: str) -> Optional[dict]:
    """Get quiz for a video"""
    result = supabase.table("quizzes") \
        .select("*") \
        .eq("video_id", video_id) \
        .single() \
        .execute()
    return result.data


async def create_quiz(quiz_data: dict) -> dict:
    """Create a new quiz"""
    result = supabase.table("quizzes").insert(quiz_data).execute()
    return result.data[0] if result.data else None


async def save_quiz_result(result_data: dict) -> dict:
    """Save quiz result"""
    result = supabase.table("quiz_results").insert(result_data).execute()
    return result.data[0] if result.data else None


async def get_user_quiz_results(user_id: str) -> List[dict]:
    """Get all quiz results for a user"""
    result = supabase.table("quiz_results") \
        .select("*") \
        .eq("user_id", user_id) \
        .order("taken_at", desc=True) \
        .execute()
    return result.data


async def get_user_weak_topics(user_id: str) -> List[str]:
    """Get aggregated weak topics for a user"""
    results = await get_user_quiz_results(user_id)
    weak_topics = set()
    for r in results:
        weak_topics.update(r.get("weak_topics", []))
    return list(weak_topics)


# ==================== ROADMAP CRUD ====================

async def get_roadmap_options() -> List[dict]:
    """Get available roadmap templates"""
    # For now, return hardcoded roadmap options
    # In production, this would be a separate table
    return [
        {
            "roadmap_id": "python-basics",
            "title": "Python Basics",
            "description": "Learn Python from scratch",
            "total_videos": 15,
            "estimated_hours": 10,
            "difficulty": "beginner"
        },
        {
            "roadmap_id": "web-development",
            "title": "Web Development",
            "description": "HTML, CSS, JavaScript fundamentals",
            "total_videos": 20,
            "estimated_hours": 15,
            "difficulty": "beginner"
        },
        {
            "roadmap_id": "data-science",
            "title": "Data Science Fundamentals",
            "description": "Learn data analysis with Python",
            "total_videos": 18,
            "estimated_hours": 12,
            "difficulty": "intermediate"
        }
    ]


async def create_user_roadmap(roadmap_data: dict) -> dict:
    """Create a roadmap for a user"""
    result = supabase.table("roadmaps").insert(roadmap_data).execute()
    return result.data[0] if result.data else None


async def get_user_roadmaps(user_id: str) -> List[dict]:
    """Get user's active roadmaps"""
    result = supabase.table("roadmaps") \
        .select("*") \
        .eq("user_id", user_id) \
        .order("started_at", desc=True) \
        .execute()
    return result.data


async def update_roadmap_progress(roadmap_id: str, progress: int) -> dict:
    """Update roadmap progress"""
    result = supabase.table("roadmaps") \
        .update({"progress": progress, "updated_at": "now()"}) \
        .eq("id", roadmap_id) \
        .execute()
    return result.data[0] if result.data else None


# ==================== RECOMMENDATIONS CACHE ====================

async def get_cached_recommendations(user_id: str) -> Optional[dict]:
    """Get cached recommendations if not expired"""
    # Don't use .single() - it crashes if 0 rows returned!
    result = supabase.table("recommendations_cache") \
        .select("*") \
        .eq("user_id", user_id) \
        .gt("expires_at", "now()") \
        .limit(1) \
        .execute()
    
    # Return first item or None if empty
    return result.data[0] if result.data else None


async def cache_recommendations(user_id: str, recommendations: List[str], scores: dict, expires_at: str) -> dict:
    """Cache recommendations for a user"""
    data = {
        "user_id": user_id,
        "recommended_videos": recommendations,
        "recommendation_scores": scores,
        "expires_at": expires_at
    }
    
    # Upsert
    existing = supabase.table("recommendations_cache") \
        .select("id") \
        .eq("user_id", user_id) \
        .execute()
    
    if existing.data:
        result = supabase.table("recommendations_cache") \
            .update(data) \
            .eq("user_id", user_id) \
            .execute()
    else:
        result = supabase.table("recommendations_cache") \
            .insert(data) \
            .execute()
    
    return result.data[0] if result.data else None


async def invalidate_recommendations_cache(user_id: str):
    """Delete cached recommendations for a user"""
    supabase.table("recommendations_cache") \
        .delete() \
        .eq("user_id", user_id) \
        .execute()
