from pathlib import Path
from dotenv import load_dotenv
import os
from supabase import create_client

load_dotenv(Path('backend/.env'))
supabase = create_client(os.getenv('SUPABASE_URL'), os.getenv('SUPABASE_KEY'))

result = supabase.table('videos').select('id, title, youtube_id, duration, category, topic').limit(10).execute()

print('=== Videos in Database ===\n')
for v in result.data:
    print(f"ID: {v['id']}")
    print(f"Title: {v['title']}")
    print(f"YouTube ID: {v.get('youtube_id', 'No YT ID')}")
    print(f"Category: {v.get('category', 'N/A')}")
    print(f"Topic: {v.get('topic', 'N/A')}")
    print(f"Duration: {v.get('duration', 0)}")
    print('-' * 60)
