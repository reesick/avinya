import os
from pathlib import Path
from dotenv import load_dotenv
from supabase import create_client, Client

backend_env = Path(__file__).parent / 'backend' / '.env'
load_dotenv(backend_env)

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Get a sample user_profile to see the schema
result = supabase.table("user_profiles").select("*").limit(1).execute()

if result.data:
    print("=== user_profiles columns ===")
    print(result.data[0].keys())
else:
    print("No user profiles found")
