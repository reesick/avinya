from typing import Optional, Dict, Any
import httpx
from app.core.config import settings


class RecommendationService:
	def __init__(self):
		self.base_url = settings.ML_ENGINE_URL.rstrip("/")

	async def get_user_recommendations(
		self, user_id: str, limit: int = 10, strategies: Optional[str] = None
	) -> Dict[str, Any]:
		params = {"limit": limit}
		if strategies:
			params["strategies"] = strategies

		url = f"{self.base_url}/api/recommendations/for-user/{user_id}"

		async with httpx.AsyncClient(timeout=20.0) as client:
			response = await client.get(url, params=params)
			response.raise_for_status()
			return response.json()

	async def get_similar_videos(self, video_id: str, limit: int = 10) -> Dict[str, Any]:
		params = {"limit": limit}
		url = f"{self.base_url}/api/recommendations/similar/{video_id}"

		async with httpx.AsyncClient(timeout=20.0) as client:
			response = await client.get(url, params=params)
			response.raise_for_status()
			return response.json()
