import os
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()

url = os.getenv("SUPABASE_URL")
key = os.getenv("SUPABASE_KEY")  # Should be service_role key
anon_key = os.getenv("SUPABASE_ANON_KEY")

print("=== SUPABASE CONFIG ===")
print(f"URL: {url}")
print(f"Service Key starts with: {key[:20] if key else 'MISSING'}...")
print(f"Anon Key starts with: {anon_key[:20] if anon_key else 'MISSING'}...")

try:
    # Test with service role key
    supabase = create_client(url, key)
    print("✅ Service role client created")
    
    # Try a simple auth operation
    print("\n=== TESTING AUTH ===")
    try:
        # Try signup
        test_email = f"test{os.urandom(4).hex()}@example.com"
        print(f"Testing with email: {test_email}")
        
        auth_response = supabase.auth.sign_up({
            "email": test_email,
            "password": "TestPass123!"
        })
        
        if auth_response.user:
            print(f"✅ Signup successful! User ID: {auth_response.user.id}")
        else:
            print(f"❌ Signup failed: {auth_response}")
            
    except Exception as auth_error:
        print(f"❌ Auth error: {auth_error}")
    
    # Test database access
    print("\n=== TESTING DATABASE ===")
    try:
        response = supabase.table("videos").select("*").limit(1).execute()
        print(f"✅ Database access: {len(response.data)} videos found")
    except Exception as db_error:
        print(f"❌ Database error: {db_error}")
        
except Exception as e:
    print(f"❌ Supabase client creation failed: {e}")