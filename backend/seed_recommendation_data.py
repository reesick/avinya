import os
import uuid
from datetime import datetime, timedelta
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_KEY")  # Using SUPABASE_KEY instead of SERVICE_KEY

client = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)

# YouTube Videos for testing
YOUTUBE_VIDEOS = [
    {
        "title": "Python Basics Tutorial",
        "description": "Learn Python fundamentals from scratch",
        "youtube_id": "rfscVS0vtik",
        "topic": "Python",
        "difficulty": "beginner",
        "duration": 3600
    },
    {
        "title": "Advanced Python - OOP",
        "description": "Object-oriented programming in Python",
        "youtube_id": "SqvVm3QiQ0w",
        "topic": "Python",
        "difficulty": "advanced",
        "duration": 4800
    },
    {
        "title": "Web Development with React",
        "description": "Build modern web apps with React",
        "youtube_id": "bMknfKXILEI",
        "topic": "Web Development",
        "difficulty": "intermediate",
        "duration": 5400
    },
    {
        "title": "JavaScript ES6 Crash Course",
        "description": "Learn modern JavaScript features",
        "youtube_id": "nZ1DdSerFE8",
        "topic": "JavaScript",
        "difficulty": "intermediate",
        "duration": 2700
    },
    {
        "title": "Data Structures and Algorithms",
        "description": "Master DSA for interviews",
        "youtube_id": "BBpAmxU_NQo",
        "topic": "Algorithms",
        "difficulty": "advanced",
        "duration": 6000
    },
    {
        "title": "Machine Learning Basics",
        "description": "Introduction to ML and AI",
        "youtube_id": "ukzFI9rgwfU",
        "topic": "Machine Learning",
        "difficulty": "intermediate",
        "duration": 4200
    },
    {
        "title": "SQL Database Tutorial",
        "description": "Master SQL queries and database design",
        "youtube_id": "HXV3zeQKqGY",
        "topic": "Databases",
        "difficulty": "beginner",
        "duration": 3600
    },
    {
        "title": "CSS Grid and Flexbox",
        "description": "Master modern CSS layout techniques",
        "youtube_id": "M3qBJv7srtI",
        "topic": "CSS",
        "difficulty": "intermediate",
        "duration": 1800
    },
    {
        "title": "Node.js Backend Development",
        "description": "Build scalable backend with Node.js",
        "youtube_id": "fBNz5xF-Kx4",
        "topic": "Backend",
        "difficulty": "intermediate",
        "duration": 5400
    },
    {
        "title": "Docker Containerization",
        "description": "Learn Docker for deployment",
        "youtube_id": "3c-iBn73dDE",
        "topic": "DevOps",
        "difficulty": "advanced",
        "duration": 3000
    },
    {
        "title": "Git Version Control",
        "description": "Master Git and GitHub workflow",
        "youtube_id": "RGOj5yH7evk",
        "topic": "Git",
        "difficulty": "beginner",
        "duration": 1500
    },
    {
        "title": "TypeScript Complete Guide",
        "description": "Learn TypeScript from basics to advanced",
        "youtube_id": "d56mG7DmwzA",
        "topic": "TypeScript",
        "difficulty": "intermediate",
        "duration": 7200
    },
    {
        "title": "REST API Design Best Practices",
        "description": "Design scalable and maintainable APIs",
        "youtube_id": "cGdwH7TvlCc",
        "topic": "API Design",
        "difficulty": "intermediate",
        "duration": 2400
    },
    {
        "title": "Cloud Computing with AWS",
        "description": "Deploy applications on AWS cloud",
        "youtube_id": "ulprqHHWlng",
        "topic": "Cloud",
        "difficulty": "advanced",
        "duration": 4800
    },
    {
        "title": "Testing and TDD",
        "description": "Write unit tests and practice TDD",
        "youtube_id": "Jv2uxzhPFl4",
        "topic": "Testing",
        "difficulty": "intermediate",
        "duration": 3300
    }
]

def seed_videos():
    """Add YouTube videos to database"""
    print("Adding YouTube videos...")
    added_videos = []
    
    for video in YOUTUBE_VIDEOS:
        video_data = {
            "title": video["title"],
            "description": video["description"],
            "category": video["topic"],
            "youtube_id": video["youtube_id"],
            "youtube_url": f"https://www.youtube.com/watch?v={video['youtube_id']}",
            "video_url": f"https://www.youtube.com/watch?v={video['youtube_id']}",
            "topic": video["topic"],
            "difficulty": video["difficulty"],
            "duration": video["duration"],
            "source": "youtube",
            "thumbnail_url": f"https://img.youtube.com/vi/{video['youtube_id']}/maxresdefault.jpg"
        }
        
        try:
            response = client.table("videos").insert(video_data).execute()
            if response.data:
                added_videos.append(response.data[0])
                print(f"✓ Added: {video['title']}")
        except Exception as e:
            print(f"✗ Error adding {video['title']}: {e}")
    
    return added_videos

def get_all_users():
    """Get all users from database"""
    try:
        response = client.table("user_profiles").select("id").execute()
        return [user['id'] for user in response.data]
    except Exception as e:
        print(f"Error fetching users: {e}")
        return []

def seed_interactions(users, videos):
    """Seed 15 interactions per user"""
    print("\nAdding interactions (15 per user)...")
    interaction_types = ["like", "dislike", "bookmark", "view"]
    
    added_count = 0
    for user_id in users:
        # Add 15 interactions per user
        for i in range(15):
            video = videos[i % len(videos)]
            interaction_type = interaction_types[i % len(interaction_types)]
            
            try:
                client.table("interactions").upsert({
                    "user_id": user_id,
                    "video_id": video['id'],
                    "interaction_type": interaction_type,
                    "timestamp": (datetime.now() - timedelta(days=i)).isoformat()
                }).execute()
                added_count += 1
            except Exception as e:
                print(f"Error adding interaction: {e}")
    
    print(f"✓ Added {added_count} interactions")

def seed_watch_history(users, videos):
    """Seed 15 watch records per user"""
    print("\nAdding watch history (15 per user)...")
    
    added_count = 0
    for user_id in users:
        # Add 15 watch records per user
        for i in range(15):
            video = videos[i % len(videos)]
            watch_duration = int(video['duration'] * (0.5 + (i % 10) / 10))
            completion = int((watch_duration / video['duration']) * 100)
            
            try:
                client.table("watch_history").insert({
                    "user_id": user_id,
                    "video_id": video['id'],
                    "watch_duration": watch_duration,
                    "completion_percentage": min(completion, 100),
                    "watched_at": (datetime.now() - timedelta(days=i)).isoformat()
                }).execute()
                added_count += 1
            except Exception as e:
                print(f"Error adding watch record: {e}")
    
    print(f"✓ Added {added_count} watch history records")

def seed_user_skills(users):
    """Seed 15 skills per user"""
    print("\nAdding user skills (15 per user)...")
    
    skills = ["Python", "JavaScript", "React", "TypeScript", "Node.js", 
              "SQL", "MongoDB", "Docker", "Git", "REST API", 
              "HTML", "CSS", "Machine Learning", "AWS", "DevOps"]
    
    added_count = 0
    for user_id in users:
        for i, skill in enumerate(skills):
            proficiency = 0.3 + (i * 0.05)  # Varies from 0.3 to 1.0
            
            try:
                client.table("user_skills").insert({
                    "user_id": user_id,
                    "skill_name": skill,
                    "proficiency_level": min(proficiency, 1.0),
                    "last_updated": datetime.now().isoformat()
                }).execute()
                added_count += 1
            except Exception as e:
                print(f"Error adding skill: {e}")
    
    print(f"✓ Added {added_count} user skills")

def main():
    print("=" * 50)
    print("SEEDING RECOMMENDATION DATA")
    print("=" * 50)
    
    # Seed videos
    videos = seed_videos()
    if not videos:
        print("No videos to seed interactions with!")
        return
    
    # Get users
    users = get_all_users()
    if not users:
        print("No users found! Please create users first.")
        return
    
    print(f"\nFound {len(users)} users and {len(videos)} videos")
    
    # Seed interactions, watch history, and skills
    seed_interactions(users, videos)
    seed_watch_history(users, videos)
    seed_user_skills(users)
    
    print("\n" + "=" * 50)
    print("✅ SEEDING COMPLETE")
    print("=" * 50)
    print(f"Summary:")
    print(f"  - Videos: {len(videos)} YouTube videos added")
    print(f"  - Users: {len(users)} users")
    print(f"  - Interactions: {len(users) * 15} (15 per user)")
    print(f"  - Watch History: {len(users) * 15} (15 per user)")
    print(f"  - Skills: {len(users) * 15} (15 per user)")

if __name__ == "__main__":
    main()
