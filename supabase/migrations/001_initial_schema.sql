-- =====================================================
-- EduTube Database Schema
-- Section 10 from EDUTUBE_PROJECT_DOCUMENTATION.md
-- =====================================================

-- Table 1: videos
CREATE TABLE videos (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    creator VARCHAR(100),
    category VARCHAR(50) NOT NULL,
    tags TEXT[] DEFAULT '{}',
    duration INTEGER NOT NULL,
    difficulty VARCHAR(20) CHECK (difficulty IN ('beginner', 'intermediate', 'advanced')),
    upload_date TIMESTAMP DEFAULT NOW(),
    video_url TEXT NOT NULL,
    thumbnail_url TEXT,
    views INTEGER DEFAULT 0,
    avg_completion_rate FLOAT DEFAULT 0.0,
    avg_quiz_score FLOAT DEFAULT 0.0,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Table 2: user_profiles
CREATE TABLE user_profiles (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE,
    full_name VARCHAR(100),
    interests TEXT[] DEFAULT '{}',
    goals TEXT,
    skill_level JSONB DEFAULT '{}',
    preferred_duration VARCHAR(20),
    total_watch_time INTEGER DEFAULT 0,
    videos_completed INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(user_id)
);

-- Table 3: user_video_interactions
CREATE TABLE user_video_interactions (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES user_profiles(id) ON DELETE CASCADE,
    video_id UUID REFERENCES videos(id) ON DELETE CASCADE,
    watch_duration INTEGER NOT NULL,
    completion_percentage FLOAT NOT NULL CHECK (completion_percentage >= 0 AND completion_percentage <= 1),
    quiz_score FLOAT CHECK (quiz_score >= 0 AND quiz_score <= 1),
    engagement_score FLOAT GENERATED ALWAYS AS (
        CASE 
            WHEN quiz_score IS NULL THEN completion_percentage
            ELSE (0.5 * completion_percentage + 0.5 * quiz_score)
        END
    ) STORED,
    liked BOOLEAN DEFAULT FALSE,
    watched_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Table 4: quizzes
CREATE TABLE quizzes (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    video_id UUID REFERENCES videos(id) ON DELETE CASCADE,
    questions JSONB NOT NULL,
    created_by UUID REFERENCES user_profiles(id),
    created_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(video_id)
);

-- Table 5: quiz_results
CREATE TABLE quiz_results (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES user_profiles(id) ON DELETE CASCADE,
    video_id UUID REFERENCES videos(id) ON DELETE CASCADE,
    quiz_id UUID REFERENCES quizzes(id) ON DELETE CASCADE,
    score FLOAT NOT NULL CHECK (score >= 0 AND score <= 1),
    total_questions INTEGER NOT NULL,
    correct_answers INTEGER NOT NULL,
    weak_topics TEXT[] DEFAULT '{}',
    topic_scores JSONB DEFAULT '{}',
    taken_at TIMESTAMP DEFAULT NOW()
);

-- Table 6: roadmaps
CREATE TABLE roadmaps (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES user_profiles(id) ON DELETE CASCADE,
    roadmap_id VARCHAR(100) NOT NULL,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    video_sequence UUID[] NOT NULL,
    progress INTEGER DEFAULT 0 CHECK (progress >= 0 AND progress <= 100),
    started_at TIMESTAMP DEFAULT NOW(),
    completed_at TIMESTAMP,
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Table 7: recommendations_cache
CREATE TABLE recommendations_cache (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES user_profiles(id) ON DELETE CASCADE,
    recommended_videos UUID[] NOT NULL,
    recommendation_scores JSONB DEFAULT '{}',
    generated_at TIMESTAMP DEFAULT NOW(),
    expires_at TIMESTAMP NOT NULL,
    UNIQUE(user_id)
);
