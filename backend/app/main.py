from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import logging
from app.core.config import settings
from app.routers.auth import router as auth_router
from app.routers.videos import router as videos_router
from app.routers.test import router as test_router
from app.routers.recommendations import router as recommendations_router
from app.routers.interactions import router as interactions_router
from app.routers.quizzes import router as quizzes_router
from app.routers.adaptive_learning import router as adaptive_learning_router
from app.routers.chat import router as chat_router
from app.routers.progress import router as progress_router

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

app = FastAPI(
    title="EduTube API",
    description="Personalized Learning Recommendation Platform",
    version="1.0.0",
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(auth_router, prefix="/api/auth", tags=["Authentication"])
app.include_router(videos_router, prefix="/api/videos", tags=["Videos"])
app.include_router(recommendations_router, prefix="/api/recommendations", tags=["Recommendations"])
app.include_router(interactions_router, prefix="/api/interactions", tags=["Interactions"])
app.include_router(quizzes_router, prefix="/api/quizzes", tags=["Quizzes"])
app.include_router(chat_router, prefix="/api/chat", tags=["Chat"])
app.include_router(progress_router, prefix="/api/progress", tags=["Progress"])
app.include_router(adaptive_learning_router)  # Includes /api/adaptive prefix
app.include_router(test_router, prefix="/api/test", tags=["Test"])

# Simple test routes
@app.get("/")
async def root():
    return {"message": "EduTube API is running", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}

@app.get("/test-config")
async def test_config():
    return {
        "supabase_configured": bool(settings.SUPABASE_URL),
        "cors_origins": settings.ALLOWED_ORIGINS,
        "debug": settings.DEBUG
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )