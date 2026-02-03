import random
from typing import List, Dict, Any
from datetime import datetime, timedelta
from faker import Faker

from app.models.video import Video, Difficulty
from app.models.user import User, LearningStyle

fake = Faker()


class DummyDataGenerator:
    """Generate realistic dummy data for testing algorithms"""

    @staticmethod
    def generate_videos(count: int = 100) -> List[Video]:
        """Generate videos with meaningful tags for testing"""

        category_configs = {
            "Programming": {
                "tags_pool": ["python", "javascript", "java", "c++", "go", "rust"],
                "concepts_pool": [
                    "variables", "functions", "classes",
                    "oop", "algorithms", "data-structures"
                ],
                "instructors": ["Alex Johnson", "Mike Wilson"]
            },
            "Data Science": {
                "tags_pool": [
                    "data-science", "machine-learning",
                    "statistics", "analytics", "visualization"
                ],
                "concepts_pool": [
                    "regression", "classification",
                    "clustering", "nlp", "computer-vision"
                ],
                "instructors": ["Dr. Sarah Chen", "Lisa Wang"]
            },
            "Web Development": {
                "tags_pool": [
                    "web-development", "frontend",
                    "backend", "fullstack", "react", "nodejs"
                ],
                "concepts_pool": [
                    "html", "css", "javascript",
                    "apis", "databases", "deployment"
                ],
                "instructors": ["Emma Davis", "James Brown"]
            },
            "AI/ML": {
                "tags_pool": [
                    "ai", "machine-learning",
                    "deep-learning", "neural-networks", "nlp"
                ],
                "concepts_pool": [
                    "neural-networks", "deep-learning",
                    "reinforcement-learning", "computer-vision"
                ],
                "instructors": ["Robert Kim", "Maria Garcia"]
            },
            "DevOps": {
                "tags_pool": [
                    "devops", "docker", "kubernetes",
                    "cloud", "cicd", "automation"
                ],
                "concepts_pool": [
                    "containers", "orchestration",
                    "deployment", "monitoring"
                ],
                "instructors": ["David Lee", "Alex Johnson"]
            }
        }

        videos: List[Video] = []
        categories = list(category_configs.keys())

        for i in range(count):
            category = random.choice(categories)
            config = category_configs[category]

            tags = [category.lower().replace(" ", "-")]
            tags.extend(random.sample(config["tags_pool"], random.randint(2, 4)))
            tags.append(random.choice(["tutorial", "course", "guide"]))

            concepts = random.sample(config["concepts_pool"], random.randint(2, 4))

            difficulty = random.choices(
                [Difficulty.BEGINNER, Difficulty.INTERMEDIATE, Difficulty.ADVANCED],
                weights=[0.4, 0.4, 0.2],
            )[0]

            created_date = fake.date_time_between(start_date="-1y", end_date="now")
            updated_date = created_date + timedelta(days=random.randint(0, 30))

            video = Video(
                id=f"vid_{i + 1:03d}",
                title=f"{category}: {fake.catch_phrase()}",
                description=fake.paragraph(nb_sentences=3),
                thumbnail_url=f"https://picsum.photos/400/225?random={i}",
                video_url=f"https://storage.example.com/videos/video_{i + 1}.mp4",
                duration=random.choice([300, 450, 600, 900, 1200, 1800]),
                difficulty=difficulty,
                category=category,
                tags=tags,
                instructor=random.choice(config["instructors"]),
                views=random.randint(1_000, 50_000),
                average_rating=round(random.uniform(3.5, 5.0), 1),
                learning_objectives=[
                    fake.sentence() for _ in range(random.randint(2, 4))
                ],
                prerequisites=random.sample(
                    ["basics", "fundamentals", "intro"],
                    random.randint(0, 2),
                ),
                concepts=concepts,
                transcript=fake.paragraph(nb_sentences=random.randint(5, 15)),
                created_at=created_date,
                updated_at=updated_date,
            )

            videos.append(video)

        return videos

    @staticmethod
    def generate_users(count: int = 20) -> List[User]:
        """Generate users with specific interest profiles"""

        archetypes = [
            {
                "id_suffix": "001",
                "interests": [
                    "python", "programming",
                    "algorithms", "data-structures", "web-development"
                ],
                "skill_range": (50, 80),
                "learning_path": [
                    "python-basics", "functions",
                    "oop", "web-frameworks"
                ],
            },
            {
                "id_suffix": "002",
                "interests": [
                    "data-science", "machine-learning",
                    "statistics", "python", "analytics"
                ],
                "skill_range": (60, 90),
                "learning_path": [
                    "statistics", "ml-basics",
                    "deep-learning", "nlp"
                ],
            },
            {
                "id_suffix": "003",
                "interests": [
                    "web-development", "javascript",
                    "react", "nodejs", "css", "html"
                ],
                "skill_range": (40, 75),
                "learning_path": [
                    "html-css", "javascript",
                    "react", "backend"
                ],
            },
            {
                "id_suffix": "004",
                "interests": [
                    "ai", "machine-learning",
                    "deep-learning", "python",
                    "neural-networks", "data-science"
                ],
                "skill_range": (70, 95),
                "learning_path": [
                    "python", "ml-fundamentals",
                    "deep-learning", "computer-vision"
                ],
            },
        ]

        users: List[User] = []

        for i in range(count):
            archetype = archetypes[i % len(archetypes)]
            created_date = fake.date_time_between(start_date="-6m", end_date="now")

            user = User(
                id=f"user_{i + 1:03d}",
                email=fake.email(),
                name=fake.name(),
                avatar_url=f"https://api.dicebear.com/7.x/avataaars/svg?seed={i}",
                interests=archetype["interests"],
                learning_style=random.choice(list(LearningStyle)),
                skill_level=random.uniform(*archetype["skill_range"]),
                weekly_goal_hours=random.choice([5, 10, 15, 20]),
                current_learning_path=archetype["learning_path"],
                confidence_level=random.uniform(30, 90),
                created_at=created_date,
            )

            users.append(user)

        return users

    @staticmethod
    def generate_watch_history(
        user_id: str,
        videos: List[Video],
        count: int = 15,
    ) -> List[Dict[str, Any]]:
        """Generate realistic watch history"""

        history: List[Dict[str, Any]] = []
        user_num = int(user_id.split("_")[1]) if "_" in user_id else 1

        for i in range(count):
            if user_num == 1:
                preferred_categories = ["Programming", "Web Development"]
            elif user_num == 2:
                preferred_categories = ["Data Science", "AI/ML"]
            elif user_num == 3:
                preferred_categories = ["Web Development", "Programming"]
            else:
                preferred_categories = ["Programming", "Data Science"]

            if random.random() < 0.7:
                preferred_videos = [
                    v for v in videos if v.category in preferred_categories
                ]
                video = random.choice(preferred_videos or videos)
            else:
                video = random.choice(videos)

            watched_at = datetime.now() - timedelta(
                days=random.randint(0, 30),
                hours=random.randint(0, 23),
            )

            category_match = video.category in preferred_categories

            completion_rate = (
                random.uniform(0.7, 1.0)
                if category_match
                else random.uniform(0.3, 0.8)
            )

            quiz_score = (
                random.randint(70, 100)
                if category_match
                else random.randint(40, 80)
            )

            history.append(
                {
                    "id": f"hist_{user_id}_{i}",
                    "user_id": user_id,
                    "video_id": video.id,
                    "watched_at": watched_at.isoformat(),
                    "completion_rate": round(completion_rate, 2),
                    "quiz_score": quiz_score,
                    "confidence_before": random.randint(2, 5),
                    "confidence_after": min(
                        5,
                        max(
                            1,
                            random.randint(2, 5)
                            + (1 if category_match else -1),
                        ),
                    ),
                    "notes": fake.sentence()
                    if random.random() < 0.3
                    else None,
                }
            )

        history.sort(key=lambda x: x["watched_at"], reverse=True)
        return history
