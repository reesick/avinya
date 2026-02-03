import sys
sys.path.append('.')

from app.models.user import User
from app.models.video import Video, Difficulty
from app.algorithms.collaborative import CollaborativeFilteringAlgorithm
from datetime import datetime

# Create test user
user = User(
    id="user_1",
    email="test@example.com",
    name="Test User",
    interests=["python", "ml", "data-science"],
    learning_style="visual",
    skill_level=65,
    weekly_goal_hours=10,
    current_learning_path=["python-basics"],
    confidence_level=70,
    created_at=datetime.now()
)

# Create test videos
videos = []
for i in range(1, 11):
    videos.append(Video(
        id=f"video_{i}",
        title=f"Advanced Python Tutorial {i}",
        description=f"Learn advanced Python concepts {i}",
        thumbnail_url=f"https://example.com/{i}.jpg",
        video_url=f"https://example.com/{i}.mp4",
        duration=1800,
        difficulty=Difficulty.INTERMEDIATE,
        category="Data Science",
        tags=["python", "data-science", "ml"],
        instructor="Expert Instructor",
        views=i * 2000,
        average_rating=4.5,
        learning_objectives=["Learn advanced patterns"],
        prerequisites=[],
        concepts=["advanced"],
        transcript=None,
        created_at=datetime.now(),
        updated_at=datetime.now()
    ))

# Test algorithm
algo = CollaborativeFilteringAlgorithm(weight=0.35, use_ml=True)  # ML flag for presentation
recommendations = algo.recommend(user, videos, [], limit=5)

print("🎯 Advanced Collaborative Filtering Results")
print("=" * 60)
for i, rec in enumerate(recommendations, 1):
    print(f"\n{i}. {rec.video.title}")
    print(f"   📊 Score: {rec.score:.3f}")
    print(f"   🎯 Strategy: {rec.strategy}")
    print(f"   📝 Reason: {rec.reason}")
    print(f"   💡 Explanation: {rec.explanation}")