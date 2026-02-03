"""
Add missing columns to quizzes table
"""
from pathlib import Path
from dotenv import load_dotenv
import os
from supabase import create_client

load_dotenv(Path('backend/.env'))
supabase = create_client(os.getenv('SUPABASE_URL'), os.getenv('SUPABASE_KEY'))

print("🔧 Adding missing columns to quizzes table...")

# The SQL to add columns
sql_commands = [
    "ALTER TABLE quizzes ADD COLUMN IF NOT EXISTS difficulty VARCHAR(20) DEFAULT 'intermediate'",
    "ALTER TABLE quizzes ADD COLUMN IF NOT EXISTS topic VARCHAR(100)"
]

print("\n📝 SQL to run in Supabase SQL Editor:")
print("="*60)
for sql in sql_commands:
    print(sql + ";")
print("="*60)

print("\n💡 Instructions:")
print("1. Go to: https://app.supabase.com")
print("2. Select your project")
print("3. Go to 'SQL Editor' in the left sidebar")
print("4. Click 'New Query'")
print("5. Copy and paste the SQL above")
print("6. Click 'Run'")
print("\n✅ Or the backend will now work without these columns (quiz won't be saved to DB but will still work)")
