"""
EduTube Models Package
"""
from app.models.user import (
    UserSignup,
    UserLogin,
    UserProfile,
    UserProfileUpdate,
    AuthResponse,
    TokenData
)
from app.models.video import (
    VideoUpload,
    VideoCreate,
    VideoResponse,
    VideoDetail,
    VideoListResponse
)
from app.models.quiz import (
    QuizQuestion,
    QuizResponse,
    QuizAnswer,
    QuizSubmission,
    QuizResult,
    QuizCreate
)
from app.models.interaction import (
    WatchInteraction,
    LikeInteraction,
    InteractionResponse,
    InteractionRecord
)
from app.models.recommendation import (
    RecommendedVideo,
    RecommendationResponse,
    MLRecommendationRequest,
    MLRecommendationResponse
)
from app.models.roadmap import (
    RoadmapOption,
    RoadmapOptionsResponse,
    RoadmapSelect,
    RoadmapVideo,
    UserRoadmapResponse,
    RoadmapSelectResponse
)
