"""
EduTube Backend Configuration
Section 7.1 from EDUTUBE_PROJECT_DOCUMENTATION.md
"""
from pydantic_settings import BaseSettings
from typing import List
import json


class Settings(BaseSettings):
    # Supabase
    SUPABASE_URL: str
    SUPABASE_ANON_KEY: str
    SUPABASE_SERVICE_ROLE_KEY: str
    
    # JWT
    JWT_SECRET: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Server
    BACKEND_HOST: str = "0.0.0.0"
    BACKEND_PORT: int = 8000
    ALLOWED_ORIGINS: str = '["http://localhost:5173","http://localhost:3000"]'
    
    # ML Engine
    ML_ENGINE_URL: str = "http://localhost:8001"
    
    @property
    def allowed_origins_list(self) -> List[str]:
        """Parse ALLOWED_ORIGINS string to list"""
        return json.loads(self.ALLOWED_ORIGINS)
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
