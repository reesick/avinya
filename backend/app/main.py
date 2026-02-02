"""
EduTube API - Main Entry Point
Section 7.1 from EDUTUBE_PROJECT_DOCUMENTATION.md
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.routers import auth, videos, interactions, quizzes, recommendations, roadmaps, progress, chatbot

# Create FastAPI app
app = FastAPI(
    title="EduTube API",
    description="Personalized Learning Recommendation Engine",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# Include routers - Section 7.1
app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(videos.router, prefix="/videos", tags=["Videos"])
app.include_router(interactions.router, prefix="/interactions", tags=["Interactions"])
app.include_router(quizzes.router, prefix="/quiz", tags=["Quizzes"])
app.include_router(recommendations.router, prefix="/recommend", tags=["Recommendations"])
app.include_router(roadmaps.router, prefix="/roadmap", tags=["Roadmaps"])
app.include_router(progress.router, prefix="/progress", tags=["Progress"])
app.include_router(chatbot.router, prefix="/chatbot", tags=["Chatbot"])


@app.get("/")
def root():
    """Health check endpoint"""
    return {"message": "EduTube API is running", "version": "1.0.0"}


@app.get("/health")
def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "supabase_url": settings.SUPABASE_URL[:30] + "...",
        "ml_engine_url": settings.ML_ENGINE_URL
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.BACKEND_HOST,
        port=settings.BACKEND_PORT,
        reload=True
    )
