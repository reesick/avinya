from fastapi import APIRouter, Depends, HTTPException, Query, status
from typing import Optional
from app.core.security import get_current_user
from app.services.recommendation_service import RecommendationService

router = APIRouter()


def get_service() -> RecommendationService:
	return RecommendationService()


@router.get("/for-user/{user_id}")
async def get_recommendations_for_user(
	user_id: str,
	limit: int = Query(10, ge=1, le=50),
	strategies: Optional[str] = Query(None),
	current_user: str = Depends(get_current_user),
	service: RecommendationService = Depends(get_service),
):
	if user_id != current_user:
		raise HTTPException(
			status_code=status.HTTP_403_FORBIDDEN,
			detail="Not authorized to access recommendations for this user",
		)

	try:
		return await service.get_user_recommendations(user_id, limit, strategies)
	except Exception as e:
		raise HTTPException(status_code=500, detail=str(e))


@router.get("/similar/{video_id}")
async def get_similar_videos(
	video_id: str,
	limit: int = Query(10, ge=1, le=20),
	service: RecommendationService = Depends(get_service),
):
	try:
		return await service.get_similar_videos(video_id, limit)
	except Exception as e:
		raise HTTPException(status_code=500, detail=str(e))
