import os
from pathlib import Path
from dotenv import load_dotenv
from supabase import create_client, Client

# Load .env from backend directory
backend_env = Path(__file__).parent / 'backend' / '.env'
load_dotenv(backend_env)

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")  # Using SUPABASE_KEY instead of SERVICE_KEY

print(f"Debug: SUPABASE_URL = {SUPABASE_URL[:30] if SUPABASE_URL else 'None'}...")
print(f"Debug: SUPABASE_KEY = {SUPABASE_KEY[:30] if SUPABASE_KEY else 'None'}...")

if not SUPABASE_URL or not SUPABASE_KEY:
    print("ERROR: Missing Supabase credentials")
    exit(1)

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

print("=== CHECKING USER SKILLS ===")
try:
    # Get the most recent users from user_profiles
    users_result = supabase.table('user_profiles').select('user_id, full_name, interests').order('created_at', desc=True).limit(5).execute()
    print(f"Recent users found: {len(users_result.data)}")
    
    for user in users_result.data:
        user_id = user['user_id']
        print(f"\nUser: {user.get('full_name', 'N/A')} ({user_id[:8]}...)")
        print(f"  Profile interests: {user.get('interests', [])}")
        
        # Get their skills
        skills_result = supabase.table('user_skills').select('skill_name, proficiency_level').eq('user_id', user_id).execute()
        if skills_result.data:
            print(f"  Skills in user_skills table:")
            for s in skills_result.data:
                print(f"    - {s['skill_name']} (proficiency: {s.get('proficiency_level', 0)})")
        else:
            print(f"  ⚠️  NO SKILLS FOUND in user_skills table")
except Exception as e:
    print(f"Error fetching users: {e}")

print("\n\n=== CHECKING VIDEOS ===")
try:
    videos_result = supabase.table('videos').select('id, title, tags, category, topic').limit(15).execute()
    print(f"Total videos found: {len(videos_result.data)}\n")
    
    python_videos = []
    ml_videos = []
    react_videos = []
    
    for v in videos_result.data:
        title = v['title']
        tags = v.get('tags', [])
        category = v.get('category', '') or ''
        topic = v.get('topic', '') or ''
        
        # Check for Python/ML content
        all_text = ' '.join([str(tags), category.lower(), topic.lower(), title.lower()])
        
        if 'python' in all_text.lower():
            python_videos.append(title)
        if 'machine learning' in all_text.lower() or 'ml' in all_text.lower():
            ml_videos.append(title)
        if 'react' in all_text.lower():
            react_videos.append(title)
        
        print(f"{title[:50]}")
        print(f"  Tags: {tags}")
        print(f"  Category: {category}")
        print(f"  Topic: {topic}")
        print()
    
    print(f"\n=== SUMMARY ===")
    print(f"Python-related videos: {len(python_videos)}")
    for v in python_videos:
        print(f"  - {v}")
    print(f"\nMachine Learning videos: {len(ml_videos)}")
    for v in ml_videos:
        print(f"  - {v}")
    print(f"\nReact videos: {len(react_videos)}")
    for v in react_videos:
        print(f"  - {v}")
        
except Exception as e:
    print(f"Error fetching videos: {e}")
