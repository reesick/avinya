import os
from pathlib import Path
from dotenv import load_dotenv
from supabase import create_client

backend_env = Path(__file__).parent / 'backend' / '.env'
load_dotenv(backend_env)

supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))

USER_ID = "4b4c5865-7be8-441e-90f4-0143aceed88e"

# Check profile
profiles = supabase.table("user_profiles").select("id, user_id, full_name").eq("user_id", USER_ID).execute()

print("=== PROFILE CHECK ===")
if profiles.data:
    for p in profiles.data:
        print(f"Profile ID: {p.get('id')}")
        print(f"User ID: {p.get('user_id')}")
        print(f"Name: {p.get('full_name')}")
        
        # Try to insert skill using this ID
        profile_id = p.get('id')
        
        print(f"\n=== ATTEMPTING SKILL INSERT ===")
        try:
            skill_data = {
                "user_id": profile_id,  # Use the ID column
                "skill_name": "Python",
                "proficiency_level": 0.7
            }
            result = supabase.table("user_skills").insert([skill_data]).execute()
            print("✅ Success with profile ID column")
        except Exception as e:
            print(f"❌ Failed with profile ID: {e}")
            
        # Try with user_id
        try:
            skill_data2 = {
                "user_id": USER_ID,  # Use the user_id from auth
                "skill_name": "Machine Learning",
                "proficiency_level": 0.6
            }
            result2 = supabase.table("user_skills").insert([skill_data2]).execute()
            print("✅ Success with auth user_id")
        except Exception as e2:
            print(f"❌ Failed with auth user_id: {e2}")
else:
    print("No profile found")
