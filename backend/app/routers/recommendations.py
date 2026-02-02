"""
EduTube Recommendations Router
Section 5.5 from EDUTUBE_PROJECT_DOCUMENTATION.md
"""
from fastapi import APIRouter, HTTPException, status, Depends
from datetime import datetime, timedelta
from typing import List
from app.models.recommendation import RecommendationResponse, RecommendedVideo
from app.core.security import get_current_user
from app.db.crud_users import get_user_profile
from app.db.crud_videos import get_videos, get_videos_by_ids
from app.db.crud_interactions import get_user_interactions
from app.db.queries import get_cached_recommendations, cache_recommendations, get_user_weak_topics
from app.utils.cache import cache

router = APIRouter()


@router.get("/{user_id}", response_model=RecommendationResponse)
async def get_recommendations(
    user_id: str,
    limit: int = 10,
    current_user: str = Depends(get_current_user)
):
    """
    GET /recommend/{user_id}
    Section 5.5 - Get Personalized Recommendations
    Section 7.3 - Router Implementation with caching
    """
    # Check in-memory cache first (use user_id consistently)
    cache_key = f"recommendations:{user_id}"
    cached = cache.get(cache_key)
    
    if cached:
        return cached
    
    # Check database cache - wrap in try/except in case table doesn't exist
    try:
        db_cached = await get_cached_recommendations(user_id)
        if db_cached:
            videos = await get_videos_by_ids(db_cached["recommended_videos"][:limit])
            scores = db_cached.get("recommendation_scores", {})
            
            recommended = [
                RecommendedVideo(
                    video_id=v["id"],
                    title=v["title"],
                    score=scores.get(v["id"], 0.5),
                    reason="Cached recommendation",
                    thumbnail_url=v.get("thumbnail_url"),
                    category=v.get("category"),
                    duration=v.get("duration")
                )
                for v in videos
            ]
            
            response = RecommendationResponse(
                user_id=user_id,
                recommended_videos=recommended,
                generated_at=db_cached["generated_at"],
                cache_expires=db_cached["expires_at"]
            )
            
            cache.set(cache_key, response, ttl=3600)
            return response
    except Exception as e:
        # Table might not exist - continue with fresh generation
        print(f"Warning: Cache lookup failed: {e}")
    
    # Generate fresh recommendations
    profile = await get_user_profile(user_id)
    
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    
    # Get user's watch history
    interactions = await get_user_interactions(profile["id"])
    watched_video_ids = [i["video_id"] for i in interactions]
    
    # Get user's interests and weak topics
    interests = profile.get("interests", [])
    weak_topics = await get_user_weak_topics(profile["id"])
    
    # Simple recommendation logic (placeholder for ML engine)
    # In production, this calls the ML engine
    recommended_videos = []
    scores_dict = {}
    
    # Strategy 1: Videos matching weak topics (high priority)
    if weak_topics:
        # Get videos that could help with weak topics
        all_videos = await get_videos(limit=50)
        for v in all_videos:
            if v["id"] not in watched_video_ids:
                video_tags = v.get("tags", [])
                for topic in weak_topics:
                    if topic.lower() in [t.lower() for t in video_tags]:
                        recommended_videos.append({
                            "video": v,
                            "score": 0.9,
                            "reason": "Weak topic improvement"
                        })
                        break
    
    # Strategy 2: Videos matching interests
    for interest in interests:
        category_videos = await get_videos(category=interest, limit=10)
        for v in category_videos:
            if v["id"] not in watched_video_ids and v["id"] not in [r["video"]["id"] for r in recommended_videos]:
                recommended_videos.append({
                    "video": v,
                    "score": 0.7,
                    "reason": f"Matches your interest in {interest}"
                })
    
    # Strategy 3: Popular videos as fallback
    if len(recommended_videos) < limit:
        popular = await get_videos(limit=20)
        for v in popular:
            if v["id"] not in watched_video_ids and v["id"] not in [r["video"]["id"] for r in recommended_videos]:
                recommended_videos.append({
                    "video": v,
                    "score": 0.5,
                    "reason": "Popular with learners"
                })
    
    # Sort by score and limit
    recommended_videos.sort(key=lambda x: x["score"], reverse=True)
    recommended_videos = recommended_videos[:limit]
    
    # Build response
    now = datetime.utcnow()
    expires = now + timedelta(hours=1)
    
    recommended = []
    for r in recommended_videos:
        v = r["video"]
        scores_dict[v["id"]] = r["score"]
        recommended.append(RecommendedVideo(
            video_id=v["id"],
            title=v["title"],
            score=r["score"],
            reason=r["reason"],
            thumbnail_url=v.get("thumbnail_url"),
            category=v.get("category"),
            duration=v.get("duration")
        ))
    
    response = RecommendationResponse(
        user_id=user_id,
        recommended_videos=recommended,
        generated_at=now,
        cache_expires=expires
    )
    
    # Cache results
    cache.set(cache_key, response, ttl=3600)
    
    # Cache in database - wrap in try/except in case table doesn't exist
    try:
        await cache_recommendations(
            user_id,  # Use user_id consistently, NOT profile["id"]
            [v["id"] for v in [r["video"] for r in recommended_videos]],
            scores_dict,
            expires.isoformat()
        )
    except Exception as e:
        print(f"Warning: Failed to cache recommendations: {e}")
    
    return response

