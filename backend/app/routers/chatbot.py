"""
EduTube Chatbot Router
Section 5.8 from EDUTUBE_PROJECT_DOCUMENTATION.md
"""
from fastapi import APIRouter, HTTPException, status, Depends
from typing import List, Optional
from pydantic import BaseModel
from app.core.security import get_current_user
from app.db.crud_users import get_user_profile
from app.db.queries import get_user_weak_topics
from app.db.crud_videos import get_videos

router = APIRouter()


class ChatRequest(BaseModel):
    user_id: str
    message: str


class ChatResponse(BaseModel):
    """
    Response for chatbot
    POST /chatbot - Section 5.8
    """
    response: str
    recommended_videos: List[str]
    action: Optional[str] = None


@router.post("/", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    current_user: str = Depends(get_current_user)
):
    """
    POST /chatbot
    Section 5.8 - Simple Rule-Based Chatbot
    """
    profile = await get_user_profile(request.user_id)
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    message = request.message.lower()
    response_text = ""
    recommended_videos = []
    action = None
    
    # Rule-based responses
    if "weak" in message or "struggle" in message or "help" in message:
        # Show weak topics
        weak_topics = await get_user_weak_topics(profile["id"])
        
        if weak_topics:
            topics_str = ", ".join(weak_topics)
            response_text = f"You're weak in: {topics_str}. I recommend focusing on videos that cover these topics."
            
            # Get videos for weak topics
            videos = await get_videos(limit=20)
            for v in videos:
                video_tags = [t.lower() for t in v.get("tags", [])]
                for topic in weak_topics:
                    if topic.lower() in video_tags:
                        recommended_videos.append(v["id"])
                        break
            recommended_videos = recommended_videos[:3]
            action = "show_weak_topics"
        else:
            response_text = "Great job! You don't have any weak topics yet. Keep learning!"
            action = "show_progress"
    
    elif "progress" in message or "how am i doing" in message or "stats" in message:
        # Show progress
        total_watch = profile.get("total_watch_time", 0)
        videos_completed = profile.get("videos_completed", 0)
        hours = total_watch // 3600
        minutes = (total_watch % 3600) // 60
        
        response_text = f"You've watched {videos_completed} videos and spent {hours}h {minutes}m learning. Keep up the great work!"
        action = "show_progress"
    
    elif "recommend" in message or "what should i watch" in message or "suggest" in message:
        # Get recommendations
        interests = profile.get("interests", [])
        
        if interests:
            category = interests[0]
            videos = await get_videos(category=category, limit=5)
            recommended_videos = [v["id"] for v in videos]
            response_text = f"Based on your interest in {category}, I recommend checking out these videos!"
        else:
            videos = await get_videos(limit=5)
            recommended_videos = [v["id"] for v in videos]
            response_text = "Here are some popular videos to get you started!"
        
        action = "show_recommendations"
    
    elif "hello" in message or "hi" in message or "hey" in message:
        response_text = f"Hello! 👋 I'm your EduTube assistant. Ask me about your progress, weak areas, or video recommendations!"
        action = "greeting"
    
    else:
        response_text = "I can help you with:\n• Showing your weak topics\n• Checking your progress\n• Recommending videos\n\nTry asking: 'What are my weak areas?' or 'Show my progress'"
        action = "help"
    
    return ChatResponse(
        response=response_text,
        recommended_videos=recommended_videos,
        action=action
    )
