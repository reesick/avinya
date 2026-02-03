from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from app.models.recommendation import Recommendation
from app.models.video import Video
from app.services.recommendation_service import RecommendationService
from app.database.data_loader import DataLoader
from app.api.schemas import RecommendationResponse

router = APIRouter()

# Dependency injection
def get_data_loader():
    return DataLoader()

def get_recommendation_service(data_loader: DataLoader = Depends(get_data_loader)):
    return RecommendationService(data_loader)

@router.get("/for-user/{user_id}")
async def get_user_recommendations(
    user_id: str,
    limit: int = Query(10, ge=1, le=50),
    strategies: Optional[str] = Query(None, description="Comma-separated list: content,collaborative,knowledge"),
    service: RecommendationService = Depends(get_recommendation_service)
):
    """
    Get personalized video recommendations for a user
    """
    try:
        # Parse strategies
        strategy_list = None
        if strategies:
            strategy_list = [s.strip() for s in strategies.split(",")]
            print(f"\n🎯 Requested strategies: {strategy_list}")
        
        recommendations = await service.get_recommendations_for_user(
            user_id=user_id,
            limit=limit,
            strategies=strategy_list
        )
        
        # Log what we're returning
        strategy_used_counts = {}
        for rec in recommendations:
            strategy_used_counts[rec.strategy] = strategy_used_counts.get(rec.strategy, 0) + 1
        
        print(f"📊 Returning {len(recommendations)} recommendations")
        for strategy, count in strategy_used_counts.items():
            print(f"  - {strategy}: {count} items")
        
        return {
            "user_id": user_id,
            "recommendations": [rec.dict() for rec in recommendations],
            "count": len(recommendations),
            "strategies_used": list(strategy_used_counts.keys()) or ["hybrid"]
        }
        
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
@router.get("/similar/{video_id}", response_model=List[Video])
async def get_similar_videos(
    video_id: str,
    limit: int = Query(10, ge=1, le=20),
    service: RecommendationService = Depends(get_recommendation_service)
):
    """
    Get videos similar to a given video
    
    - **video_id**: ID of the reference video
    - **limit**: Number of similar videos to return
    """
    try:
        videos = await service.get_similar_videos(video_id, limit)
        return videos
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.get("/learning-path/{user_id}", response_model=List[Video])
async def get_learning_path(
    user_id: str,
    target_skill: Optional[str] = Query(None),
    service: RecommendationService = Depends(get_recommendation_service)
):
    """
    Get a structured learning path for a user
    
    - **user_id**: ID of the user
    - **target_skill**: Optional target skill to learn
    """
    try:
        path = await service.get_learning_path(user_id, target_skill)
        return path
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.get("/explain/{user_id}/{video_id}")
async def explain_recommendation(
    user_id: str,
    video_id: str,
    service: RecommendationService = Depends(get_recommendation_service)
):
    """
    Explain why a video was recommended to a user
    
    - **user_id**: ID of the user
    - **video_id**: ID of the video
    """
    try:
        # Get user's recommendations
        recommendations = await service.get_recommendations_for_user(user_id, limit=50)
        
        # Find the specific video in recommendations
        for rec in recommendations:
            if rec.video.id == video_id:
                return {
                    "video_id": video_id,
                    "user_id": user_id,
                    "score": rec.score,
                    "strategy": rec.strategy,
                    "explanation": rec.explanation,
                    "reason": rec.reason
                }
        
        # If video not in recommendations, check if user watched it
        data_loader = DataLoader()
        history = await data_loader.get_user_watch_history(user_id)
        if any(h["video_id"] == video_id for h in history):
            return {
                "video_id": video_id,
                "user_id": user_id,
                "status": "already_watched",
                "message": "You've already watched this video"
            }
        
        raise HTTPException(status_code=404, detail="Video not found in recommendations")
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))