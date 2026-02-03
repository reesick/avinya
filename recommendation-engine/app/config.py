import os
from typing import Optional
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # API Configuration
    app_name: str = "Personalized Learning Recommendation Engine"
    debug: bool = True
    api_prefix: str = "/api"
    
    # Data Source Configuration
    data_source: str = "supabase"  # "dummy" or "supabase"
    
    # Dummy Data Configuration
    dummy_videos_count: int = 100
    dummy_users_count: int = 20
    
    # Algorithm Weights (SUM SHOULD BE 1.0)
    content_based_weight: float = 0.40
    collaborative_weight: float = 0.35
    knowledge_based_weight: float = 0.25
    
    # Recommendation Settings
    min_recommendation_score: float = 0.2
    max_recommendations_per_request: int = 50
    cache_ttl_seconds: int = 300  # 5 minutes
    
    # Diversity Settings
    min_category_diversity: int = 3
    difficulty_distribution: dict = {"beginner": 0.3, "intermediate": 0.5, "advanced": 0.2}
    
    # Supabase Configuration
    supabase_url: str = os.getenv("SUPABASE_URL", "")
    supabase_service_key: str = os.getenv("SUPABASE_SERVICE_KEY", "")
    
    class Config:
        env_file = ".env"

settings = Settings()