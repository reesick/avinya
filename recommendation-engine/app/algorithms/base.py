from abc import ABC, abstractmethod
from typing import List, Dict, Any

from app.models.video import Video
from app.models.user import User
from app.models.recommendation import Recommendation


class BaseRecommendationAlgorithm(ABC):
    """Base class for all recommendation algorithms"""

    def __init__(self, name: str, weight: float = 1.0):
        self.name = name
        self.weight = weight

    @abstractmethod
    def recommend(
        self,
        user_profile: User,
        videos: List[Video],
        history: List[Dict[str, Any]],
        limit: int = 10,
    ) -> List[Recommendation]:
        """
        Generate recommendations using this algorithm
        """
        pass

    def filter_watched_videos(
        self,
        videos: List[Video],
        history: List[Dict[str, Any]],
    ) -> List[Video]:
        """Filter out videos user has already watched"""
        if not history:
            return videos

        watched_ids = {
            h.get("video_id") for h in history if h.get("video_id")
        }
        return [v for v in videos if v.id not in watched_ids]

    def normalize_scores(
        self,
        recommendations: List[Recommendation],
    ) -> List[Recommendation]:
        """Normalize scores to 0–1 range"""

        if not recommendations:
            return recommendations

        scores = [r.score for r in recommendations]
        min_score = min(scores)
        max_score = max(scores)

        # If all scores are equal or too close
        if max_score - min_score < 0.001:
            # Distribute scores evenly between 0.3 and 0.9
            for i, rec in enumerate(recommendations):
                rec.score = 0.3 + (
                    0.6 * i / max(len(recommendations) - 1, 1)
                )
        else:
            # Normalize to 0.2–0.95 range (never absolute 0 or 1)
            for rec in recommendations:
                normalized = (rec.score - min_score) / (
                    max_score - min_score
                )
                rec.score = 0.2 + (0.75 * normalized)

        return recommendations

    def generate_explanation(
        self,
        video: Video,
        user: User,
        strategy: str,
    ) -> str:
        """Generate explanation for recommendation"""

        explanations = {
            "content": (
                f"Based on your interests in "
                f"{', '.join(user.interests[:2])}"
            ),
            "collaborative": (
                "Recommended by learners with similar profiles"
            ),
            "knowledge": (
                "Helps build foundational knowledge for your learning path"
            ),
            "hybrid": (
                "Combined recommendation from multiple algorithms"
            ),
        }

        return explanations.get(
            strategy,
            "Recommended based on your learning patterns",
        )
