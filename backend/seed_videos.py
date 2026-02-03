"""
Seed script to add test videos to the database
Run this to populate the database with sample video data
"""

import asyncio
from app.core.database import supabase
from datetime import datetime, timezone
import uuid

async def seed_videos():
    """Add sample videos to the database"""
    
    # Generate consistent UUIDs for test videos
    video_uuids = [
        "550e8400-e29b-41d4-a716-446655440001",  # vid-1 replacement
        "550e8400-e29b-41d4-a716-446655440002",  # vid-2 replacement
        "550e8400-e29b-41d4-a716-446655440003",  # vid-3 replacement
    ]
    
    test_videos = [
        {
            "title": "Introduction to Python Programming",
            "description": "Learn the basics of Python programming language",
            "category": "Programming",
            "tags": ["python", "programming", "beginner"],
            "duration": 1200,  # 20 minutes
            "difficulty": "beginner",
            "video_url": "https://www.youtube.com/watch?v=rfscVS0vtbw",
            "thumbnail_url": "https://via.placeholder.com/320x180.png?text=Python+Intro",
            "creator": None,
            "views": 0,
            "avg_completion_rate": 0.0,
            "avg_quiz_score": 0.0,
            "upload_date": datetime.now(timezone.utc).isoformat(),
            "created_at": datetime.now(timezone.utc).isoformat(),
            "updated_at": datetime.now(timezone.utc).isoformat(),
        },
        {
            "title": "JavaScript Fundamentals",
            "description": "Master JavaScript basics and core concepts",
            "category": "Programming",
            "tags": ["javascript", "web", "beginner"],
            "duration": 1800,  # 30 minutes
            "difficulty": "beginner",
            "video_url": "https://www.youtube.com/watch?v=W6NZfCO5SIk",
            "thumbnail_url": "https://via.placeholder.com/320x180.png?text=JavaScript+Fundamentals",
            "creator": None,
            "views": 0,
            "avg_completion_rate": 0.0,
            "avg_quiz_score": 0.0,
            "upload_date": datetime.now(timezone.utc).isoformat(),
            "created_at": datetime.now(timezone.utc).isoformat(),
            "updated_at": datetime.now(timezone.utc).isoformat(),
        },
        {
            "title": "React Complete Guide",
            "description": "Comprehensive guide to building modern web apps with React",
            "category": "Programming",
            "tags": ["react", "javascript", "web", "intermediate"],
            "duration": 3600,  # 60 minutes
            "difficulty": "intermediate",
            "video_url": "https://www.youtube.com/watch?v=Tn6-PIqc4UM",
            "thumbnail_url": "https://via.placeholder.com/320x180.png?text=React+Guide",
            "creator": None,
            "views": 0,
            "avg_completion_rate": 0.0,
            "avg_quiz_score": 0.0,
            "upload_date": datetime.now(timezone.utc).isoformat(),
            "created_at": datetime.now(timezone.utc).isoformat(),
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }
    ]
    
    print("🔵 Starting video seeding...")
    
    for i, video in enumerate(test_videos):
        try:
            # Check if video with this title already exists
            existing = supabase.table("videos").select("id").eq("title", video["title"]).execute()
            
            if existing.data:
                print(f"⚠️  Video '{video['title']}' already exists, skipping...")
                continue
            
            # Insert video (let database generate the UUID)
            response = supabase.table("videos").insert(video).execute()
            
            if response.data:
                created_id = response.data[0].get('id', 'unknown')
                print(f"✅ Created video: {video['title']} (ID: {created_id})")
            else:
                print(f"❌ Failed to create video: {video['title']}")
                
        except Exception as e:
            print(f"❌ Error creating video {video['title']}: {e}")
    
    print("\n✅ Video seeding complete!")
    
    # Show total count
    try:
        count_response = supabase.table("videos").select("*", count="exact").execute()
        print(f"📊 Total videos in database: {len(count_response.data)}")
    except Exception as e:
        print(f"❌ Error counting videos: {e}")

if __name__ == "__main__":
    asyncio.run(seed_videos())
