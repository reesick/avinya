import os
from pathlib import Path
from dotenv import load_dotenv
from supabase import create_client, Client
import uuid
from datetime import datetime

# Load .env from backend directory
backend_env = Path(__file__).parent / 'backend' / '.env'
load_dotenv(backend_env)

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Test user credentials
TEST_EMAIL = "test@avinya.com"
TEST_PASSWORD = "Test123456"
TEST_NAME = "Test User"

print("=== CREATING TEST USER ===")

try:
    # Sign up the user using Supabase Auth
    auth_response = supabase.auth.sign_up({
        "email": TEST_EMAIL,
        "password": TEST_PASSWORD,
        "options": {
            "data": {
                "full_name": TEST_NAME
            }
        }
    })
    
    if auth_response.user:
        user_id = auth_response.user.id
        print(f"✅ User created: {TEST_EMAIL}")
        print(f"   User ID: {user_id}")
        
        # Create user profile
        profile_data = {
            "user_id": user_id,
            "full_name": TEST_NAME,
            "email": TEST_EMAIL,
            "interests": ["Python", "Machine Learning"],
            "goals": ["Learn new skills"],
            "skill_level": "intermediate"
        }
        
        supabase.table("user_profiles").upsert(profile_data).execute()
        print(f"✅ User profile created")
        
        # Get the profile ID
        profile = supabase.table("user_profiles").select("id").eq("user_id", user_id).execute()
        profile_id = profile.data[0]['id']
        
        # Insert skills (using profile ID, not auth user_id)
        skills = [
            {
                "user_id": profile_id,  # Use profile.id, not auth user_id
                "skill_name": "Python",
                "proficiency_level": 0.7
            },
            {
                "user_id": profile_id,  # Use profile.id, not auth user_id
                "skill_name": "Machine Learning",
                "proficiency_level": 0.6
            }
        ]
        
        supabase.table("user_skills").insert(skills).execute()
        print(f"✅ Skills added: Python, Machine Learning")
        
        # Verify skills were inserted
        verify_skills = supabase.table("user_skills").select("*").eq("user_id", user_id).execute()
        print(f"\n=== VERIFICATION ===")
        print(f"Skills in database:")
        for skill in verify_skills.data:
            print(f"  - {skill['skill_name']} (proficiency: {skill['proficiency_level']})")
        
        print(f"\n=== LOGIN CREDENTIALS ===")
        print(f"Email: {TEST_EMAIL}")
        print(f"Password: {TEST_PASSWORD}")
        print(f"\nYou can now sign in at http://localhost:5174/login")
        
    else:
        print("❌ Failed to create user")
        
except Exception as e:
    if "User already registered" in str(e):
        print(f"ℹ️  User already exists: {TEST_EMAIL}")
        print(f"   Password: {TEST_PASSWORD}")
        print(f"\n   Attempting to add skills to existing user...")
        
        # Get user ID from auth
        try:
            # Sign in to get the user ID
            sign_in = supabase.auth.sign_in_with_password({
                "email": TEST_EMAIL,
                "password": TEST_PASSWORD
            })
            
            if sign_in.user:
                user_id = sign_in.user.id
                print(f"   User ID: {user_id}")
                
                # Ensure user profile exists
                try:
                    profile_data = {
                        "user_id": user_id,
                        "full_name": TEST_NAME,
                        "email": TEST_EMAIL,
                        "interests": ["Python", "Machine Learning"],
                        "goals": ["Learn new skills"],
                        "skill_level": "intermediate"
                    }
                    supabase.table("user_profiles").upsert(profile_data).execute()
                    print(f"✅ User profile ensured")
                except Exception as pe:
                    print(f"⚠️  Profile error: {pe}")
                
                # Delete existing skills
                # First get the profile ID (not the auth user_id)
                profile = supabase.table("user_profiles").select("id").eq("user_id", user_id).execute()
                if not profile.data:
                    print("❌ Profile not found")
                else:
                    profile_id = profile.data[0]['id']
                    print(f"   Profile ID: {profile_id}")
                    
                    supabase.table("user_skills").delete().eq("user_id", profile_id).execute()
                    
                    # Insert new skills (using profile ID, not auth user_id)
                    skills = [
                        {
                            "user_id": profile_id,  # Use profile.id, not auth user_id
                            "skill_name": "Python",
                            "proficiency_level": 0.7
                        },
                        {
                            "user_id": profile_id,  # Use profile.id, not auth user_id
                            "skill_name": "Machine Learning",
                            "proficiency_level": 0.6
                        }
                        ]
                    
                    supabase.table("user_skills").insert(skills).execute()
                    print(f"✅ Skills updated: Python, Machine Learning")
                
                print(f"\n=== LOGIN CREDENTIALS ===")
                print(f"Email: {TEST_EMAIL}")
                print(f"Password: {TEST_PASSWORD}")
                
        except Exception as e2:
            print(f"❌ Error updating existing user: {e2}")
    else:
        print(f"❌ Error: {e}")
