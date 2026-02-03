from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from app.api.endpoints import recommendations, videos, users
from app.config import settings

app = FastAPI(
    title="Personalized Learning Recommendation Engine",
    description="Recommends learning content based on student progress and interests",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(recommendations.router, prefix="/api/recommendations", tags=["recommendations"])
app.include_router(videos.router, prefix="/api/videos", tags=["videos"])
app.include_router(users.router, prefix="/api/users", tags=["users"])

@app.get("/")
async def root():
    return {
        "message": "Personalized Learning Recommendation Engine API",
        "version": "1.0.0",
        "status": "running",
        "mode": "dummy-data"  # Will change to "supabase" later
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)