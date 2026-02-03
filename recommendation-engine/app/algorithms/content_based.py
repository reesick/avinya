from typing import List, Dict, Any

from app.models.video import Video
from app.models.user import User
from app.models.recommendation import Recommendation
from app.algorithms.base import BaseRecommendationAlgorithm


class ContentBasedAlgorithm(BaseRecommendationAlgorithm):
    """Content-based filtering based on video features and user interests"""

    def __init__(self, weight: float = 0.4):
        super().__init__("content_based", weight)

    def recommend(
        self,
        user_profile: User,
        videos: List[Video],
        history: List[Dict[str, Any]],
        limit: int = 10
    ) -> List[Recommendation]:

        # Filter out already watched videos
        candidate_videos = self.filter_watched_videos(videos, history)

        if not candidate_videos:
            return []

        scored_videos = []

        for video in candidate_videos:
            interest_score = self._calculate_interest_score(video, user_profile)
            difficulty_score = self._calculate_difficulty_score(video, user_profile)
            category_score = self._calculate_category_score(video, user_profile)
            tag_density_score = self._calculate_tag_density_score(video, user_profile)

            final_score = (
                interest_score * 0.4 +
                difficulty_score * 0.3 +
                category_score * 0.2 +
                tag_density_score * 0.1
            )

            if final_score > 0.1:
                reason = self._generate_reason(
                    video,
                    user_profile,
                    interest_score,
                    difficulty_score
                )

                explanation = (
                    f"Matches {len(set(user_profile.interests) & set(video.tags))} "
                    f"of your interests at {video.difficulty.value} level"
                )

                scored_videos.append(
                    (video, final_score, reason, explanation)
                )

        scored_videos.sort(key=lambda x: x[1], reverse=True)

        recommendations = [
            Recommendation(
                video=video,
                score=score,
                reason=reason,
                strategy=self.name,
                explanation=explanation
            )
            for video, score, reason, explanation in scored_videos[:limit]
        ]

        return self.normalize_scores(recommendations)

    # ------------------------
    # Scoring helpers
    # ------------------------

    def _calculate_interest_score(self, video: Video, user: User) -> float:
        """Calculate how well video matches user interests"""

        if not user.interests or not video.tags:
            return 0.0

        score = 0.0

        user_interests = [i.lower() for i in user.interests]
        video_tags = [t.lower() for t in video.tags]

        # 1. Exact tag matches (40%)
        exact_matches = set(user_interests) & set(video_tags)
        score += len(exact_matches) * 0.4

        # 2. Category match (30%)
        video_category = video.category.lower()
        if any(interest in video_category for interest in user_interests):
            score += 0.3

        # 3. Concept matches (20%)
        video_concepts = [c.lower() for c in video.concepts]
        concept_score = 0.0
        for interest in user_interests:
            for concept in video_concepts:
                if interest in concept or concept in interest:
                    concept_score += 0.1

        score += min(concept_score, 0.2)

        # 4. Partial tag matches (10%)
        partial_score = 0.0
        for interest in user_interests:
            for tag in video_tags:
                if interest in tag or tag in interest:
                    partial_score += 0.05

        score += min(partial_score, 0.1)

        return min(score, 1.0)

    def _calculate_difficulty_score(self, video: Video, user: User) -> float:
        """Check if video difficulty matches user skill level"""

        difficulty_map = {
            "beginner": 30,
            "intermediate": 60,
            "advanced": 85
        }

        video_level = difficulty_map.get(video.difficulty.value, 50)
        user_level = user.skill_level

        ideal_difference = 15
        difference = abs(video_level - user_level)

        if difference <= ideal_difference:
            return 1.0
        elif difference <= ideal_difference * 2:
            return 0.5
        return 0.2

    def _calculate_category_score(self, video: Video, user: User) -> float:
        """Check if video category matches user interests"""

        video_category = video.category.lower()
        user_interests = [i.lower() for i in user.interests]

        if video_category in user_interests:
            return 1.0

        for interest in user_interests:
            if interest in video_category or video_category in interest:
                return 0.7

        for tag in video.tags:
            if video_category in tag.lower():
                return 0.4

        return 0.1

    def _calculate_tag_density_score(self, video: Video, user: User) -> float:
        """Calculate tag relevance density"""

        if not video.tags:
            return 0.0

        user_interests = [i.lower() for i in user.interests]
        video_tags = [t.lower() for t in video.tags]

        relevant_tags = 0
        for tag in video_tags:
            if any(interest in tag or tag in interest for interest in user_interests):
                relevant_tags += 1

        return relevant_tags / len(video.tags)

    def _generate_reason(
        self,
        video: Video,
        user: User,
        interest_score: float,
        difficulty_score: float
    ) -> str:
        """Generate human-readable explanation"""

        reasons = []

        if interest_score > 0.7:
            reasons.append("closely matches your interests")
        elif interest_score > 0.4:
            reasons.append("relates to your interests")

        if difficulty_score > 0.7:
            reasons.append("at the perfect difficulty level")
        elif difficulty_score > 0.4:
            reasons.append("appropriately challenging")

        if video.concepts:
            common = set(user.interests) & set(video.concepts)
            if common:
                reasons.append(f"covers {', '.join(list(common)[:2])}")

        return (
            f"This video {', and '.join(reasons)}"
            if reasons else
            "Recommended based on content analysis"
        )
