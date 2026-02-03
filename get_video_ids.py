import os
from pathlib import Path
from dotenv import load_dotenv
from supabase import create_client

backend_env = Path(__file__).parent / 'backend' / '.env'
load_dotenv(backend_env)

supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))

# Get videos with their actual IDs
videos = supabase.table("videos").select("id, title, tags, category, topic").execute()

print("=== ACTUAL VIDEO IDs IN DATABASE ===\n")
for v in videos.data:
    print(f"ID: {v['id']}")
    print(f"Title: {v['title']}")
    print(f"Tags: {v.get('tags', [])}")
    print(f"Category: {v.get('category', 'N/A')}")
    print()
