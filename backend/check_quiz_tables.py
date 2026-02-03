"""
Check and create quiz-related database tables in Supabase
"""
import os
from pathlib import Path
from dotenv import load_dotenv
from supabase import create_client

# Load environment variables
env_path = Path(__file__).parent / '.env'
load_dotenv(env_path)

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    print("❌ Error: SUPABASE_URL and SUPABASE_KEY must be set in .env")
    exit(1)

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

def check_table_exists(table_name: str) -> bool:
    """Check if a table exists by trying to query it"""
    try:
        result = supabase.table(table_name).select("*").limit(1).execute()
        return True
    except Exception as e:
        return False

def get_table_schema(table_name: str):
    """Try to get schema information"""
    try:
        result = supabase.table(table_name).select("*").limit(1).execute()
        if result.data:
            return list(result.data[0].keys())
        else:
            # Empty table, try to get columns another way
            return ["Table exists but is empty - columns unknown from API"]
    except Exception as e:
        return None

print("🔍 Checking Quiz Database Tables...\n")

# Tables to check
required_tables = {
    "quizzes": [
        "id", "video_id", "questions", "difficulty", 
        "created_at", "updated_at"
    ],
    "quiz_results": [
        "id", "quiz_id", "user_id", "score", 
        "correct_answers", "total_questions", "time_taken", 
        "answers", "created_at"
    ]
}

all_exist = True

for table_name, expected_columns in required_tables.items():
    exists = check_table_exists(table_name)
    
    if exists:
        print(f"✅ Table '{table_name}' exists")
        schema = get_table_schema(table_name)
        if schema:
            print(f"   Columns: {', '.join(schema)}")
            # Check for missing columns
            if isinstance(schema, list) and schema[0] != "Table exists but is empty - columns unknown from API":
                missing = set(expected_columns) - set(schema)
                if missing:
                    print(f"   ⚠️  Missing columns: {', '.join(missing)}")
        print()
    else:
        print(f"❌ Table '{table_name}' DOES NOT exist")
        print(f"   Expected columns: {', '.join(expected_columns)}")
        print()
        all_exist = False

print("\n" + "="*60)

if all_exist:
    print("✅ All required quiz tables exist!")
    print("\nYou can now use the quiz endpoints:")
    print("  - POST /api/quizzes/generate/{video_id}")
    print("  - GET /api/quizzes/{quiz_id}")
    print("  - POST /api/quizzes/submit")
    print("  - GET /api/quizzes/analytics/performance")
    print("  - GET /api/quizzes/history")
else:
    print("❌ Some tables are missing!")
    print("\n📋 To create missing tables:")
    print("1. Go to Supabase Dashboard (https://app.supabase.com)")
    print("2. Select your project")
    print("3. Go to 'SQL Editor'")
    print("4. Run the SQL from: backend/database/quiz_schema.sql")
    print("\nOr copy and paste this SQL:\n")
    
    # Print minimal SQL for missing tables
    if not check_table_exists("quizzes"):
        print("""
-- Create quizzes table
CREATE TABLE quizzes (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    video_id UUID NOT NULL REFERENCES videos(id) ON DELETE CASCADE,
    questions JSONB NOT NULL,
    difficulty VARCHAR(20) DEFAULT 'intermediate',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
CREATE INDEX idx_quizzes_video_id ON quizzes(video_id);
""")
    
    if not check_table_exists("quiz_results"):
        print("""
-- Create quiz_results table
CREATE TABLE quiz_results (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    quiz_id UUID NOT NULL REFERENCES quizzes(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES user_profiles(id) ON DELETE CASCADE,
    score DECIMAL(5, 2) NOT NULL CHECK (score >= 0 AND score <= 100),
    correct_answers INTEGER NOT NULL,
    total_questions INTEGER NOT NULL,
    time_taken INTEGER NOT NULL,
    answers JSONB NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
CREATE INDEX idx_quiz_results_quiz_id ON quiz_results(quiz_id);
CREATE INDEX idx_quiz_results_user_id ON quiz_results(user_id);
CREATE INDEX idx_quiz_results_created_at ON quiz_results(created_at DESC);
""")

print("\n" + "="*60)
