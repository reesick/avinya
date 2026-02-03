from app.core.database import supabase
import json

print("=== CHECKING USER SKILLS ===")
try:
    # Get the most recent user from user_profiles
    users_result = supabase.table('user_profiles').select('user_id, full_name, interests').order('created_at', desc=True).limit(5).execute()
    print(f"Recent users: {len(users_result.data)}")
    for user in users_result.data:
        user_id = user['user_id']
        print(f"\nUser: {user.get('full_name', 'N/A')} ({user_id})")
        print(f"  Profile interests: {user.get('interests', [])}")
        
        # Get their skills
        skills_result = supabase.table('user_skills').select('skill_name, proficiency_level').eq('user_id', user_id).execute()
        print(f"  Skills in DB: {[s['skill_name'] for s in skills_result.data]}")
except Exception as e:
    print(f"Error fetching users: {e}")

print("\n\n=== CHECKING VIDEOS ===")
try:
    videos_result = supabase.table('videos').select('id, title, tags, category, topic').limit(15).execute()
    for v in videos_result.data:
        print(f"\n{v['title']}")
        print(f"  Tags: {v.get('tags', [])}")
        print(f"  Category: {v.get('category', 'N/A')}")
        print(f"  Topic: {v.get('topic', 'N/A')}")
except Exception as e:
    print(f"Error fetching videos: {e}")
