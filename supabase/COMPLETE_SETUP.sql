-- =====================================================
-- EDUTUBE COMPLETE DATABASE SETUP
-- Copy this ENTIRE script and paste in Supabase SQL Editor
-- =====================================================

-- =====================================================
-- TABLE 1: videos
-- =====================================================
CREATE TABLE IF NOT EXISTS videos (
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

-- =====================================================
-- TABLE 2: user_profiles
-- =====================================================
CREATE TABLE IF NOT EXISTS user_profiles (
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

-- =====================================================
-- TABLE 3: user_video_interactions
-- =====================================================
CREATE TABLE IF NOT EXISTS user_video_interactions (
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

-- =====================================================
-- TABLE 4: quizzes
-- =====================================================
CREATE TABLE IF NOT EXISTS quizzes (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    video_id UUID REFERENCES videos(id) ON DELETE CASCADE,
    questions JSONB NOT NULL,
    created_by UUID REFERENCES user_profiles(id),
    created_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(video_id)
);

-- =====================================================
-- TABLE 5: quiz_results
-- =====================================================
CREATE TABLE IF NOT EXISTS quiz_results (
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

-- =====================================================
-- TABLE 6: roadmaps
-- =====================================================
CREATE TABLE IF NOT EXISTS roadmaps (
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

-- =====================================================
-- TABLE 7: recommendations_cache
-- =====================================================
CREATE TABLE IF NOT EXISTS recommendations_cache (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES user_profiles(id) ON DELETE CASCADE,
    recommended_videos UUID[] NOT NULL,
    recommendation_scores JSONB DEFAULT '{}',
    generated_at TIMESTAMP DEFAULT NOW(),
    expires_at TIMESTAMP NOT NULL,
    UNIQUE(user_id)
);

-- =====================================================
-- INDEXES FOR PERFORMANCE
-- =====================================================
CREATE INDEX IF NOT EXISTS idx_videos_category ON videos(category);
CREATE INDEX IF NOT EXISTS idx_videos_difficulty ON videos(difficulty);
CREATE INDEX IF NOT EXISTS idx_videos_tags ON videos USING GIN(tags);
CREATE INDEX IF NOT EXISTS idx_user_profiles_user_id ON user_profiles(user_id);
CREATE INDEX IF NOT EXISTS idx_interactions_user ON user_video_interactions(user_id);
CREATE INDEX IF NOT EXISTS idx_interactions_video ON user_video_interactions(video_id);
CREATE INDEX IF NOT EXISTS idx_interactions_engagement ON user_video_interactions(engagement_score DESC);
CREATE UNIQUE INDEX IF NOT EXISTS idx_user_video_unique ON user_video_interactions(user_id, video_id);
CREATE INDEX IF NOT EXISTS idx_quizzes_video ON quizzes(video_id);
CREATE INDEX IF NOT EXISTS idx_quiz_results_user ON quiz_results(user_id);
CREATE INDEX IF NOT EXISTS idx_quiz_results_video ON quiz_results(video_id);
CREATE INDEX IF NOT EXISTS idx_quiz_results_weak_topics ON quiz_results USING GIN(weak_topics);
CREATE INDEX IF NOT EXISTS idx_roadmaps_user ON roadmaps(user_id);
CREATE INDEX IF NOT EXISTS idx_roadmaps_progress ON roadmaps(progress);
CREATE INDEX IF NOT EXISTS idx_rec_cache_user ON recommendations_cache(user_id);
CREATE INDEX IF NOT EXISTS idx_rec_cache_expires ON recommendations_cache(expires_at);

-- =====================================================
-- ROW LEVEL SECURITY
-- =====================================================
ALTER TABLE videos ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_video_interactions ENABLE ROW LEVEL SECURITY;
ALTER TABLE quizzes ENABLE ROW LEVEL SECURITY;
ALTER TABLE quiz_results ENABLE ROW LEVEL SECURITY;
ALTER TABLE roadmaps ENABLE ROW LEVEL SECURITY;
ALTER TABLE recommendations_cache ENABLE ROW LEVEL SECURITY;

-- Videos: Anyone can read, authenticated users can insert
CREATE POLICY "Videos are viewable by everyone" ON videos FOR SELECT USING (true);
CREATE POLICY "Authenticated users can insert videos" ON videos FOR INSERT WITH CHECK (auth.role() = 'authenticated');

-- User profiles: Users can read/update their own profile
CREATE POLICY "Users can view own profile" ON user_profiles FOR SELECT USING (auth.uid() = user_id);
CREATE POLICY "Users can update own profile" ON user_profiles FOR UPDATE USING (auth.uid() = user_id);
CREATE POLICY "Users can insert own profile" ON user_profiles FOR INSERT WITH CHECK (auth.uid() = user_id);

-- Interactions: Users can manage their own interactions
CREATE POLICY "Users can view own interactions" ON user_video_interactions FOR SELECT USING (
    user_id IN (SELECT id FROM user_profiles WHERE user_id = auth.uid())
);
CREATE POLICY "Users can insert own interactions" ON user_video_interactions FOR INSERT WITH CHECK (
    user_id IN (SELECT id FROM user_profiles WHERE user_id = auth.uid())
);

-- Quizzes: Anyone can read
CREATE POLICY "Quizzes are viewable by everyone" ON quizzes FOR SELECT USING (true);

-- Quiz results: Users can manage their own results
CREATE POLICY "Users can view own quiz results" ON quiz_results FOR SELECT USING (
    user_id IN (SELECT id FROM user_profiles WHERE user_id = auth.uid())
);
CREATE POLICY "Users can insert own quiz results" ON quiz_results FOR INSERT WITH CHECK (
    user_id IN (SELECT id FROM user_profiles WHERE user_id = auth.uid())
);

-- Roadmaps: Users can manage their own roadmaps
CREATE POLICY "Users can view own roadmaps" ON roadmaps FOR SELECT USING (
    user_id IN (SELECT id FROM user_profiles WHERE user_id = auth.uid())
);
CREATE POLICY "Users can insert own roadmaps" ON roadmaps FOR INSERT WITH CHECK (
    user_id IN (SELECT id FROM user_profiles WHERE user_id = auth.uid())
);
CREATE POLICY "Users can update own roadmaps" ON roadmaps FOR UPDATE USING (
    user_id IN (SELECT id FROM user_profiles WHERE user_id = auth.uid())
);

-- Recommendations cache: Users can view their own cache
CREATE POLICY "Users can view own recommendations" ON recommendations_cache FOR SELECT USING (
    user_id IN (SELECT id FROM user_profiles WHERE user_id = auth.uid())
);

-- =====================================================
-- SERVICE ROLE POLICIES (for backend operations)
-- =====================================================
CREATE POLICY "Service role full access videos" ON videos FOR ALL USING (auth.jwt() ->> 'role' = 'service_role');
CREATE POLICY "Service role full access user_profiles" ON user_profiles FOR ALL USING (auth.jwt() ->> 'role' = 'service_role');
CREATE POLICY "Service role full access interactions" ON user_video_interactions FOR ALL USING (auth.jwt() ->> 'role' = 'service_role');
CREATE POLICY "Service role full access quizzes" ON quizzes FOR ALL USING (auth.jwt() ->> 'role' = 'service_role');
CREATE POLICY "Service role full access quiz_results" ON quiz_results FOR ALL USING (auth.jwt() ->> 'role' = 'service_role');
CREATE POLICY "Service role full access roadmaps" ON roadmaps FOR ALL USING (auth.jwt() ->> 'role' = 'service_role');
CREATE POLICY "Service role full access recommendations" ON recommendations_cache FOR ALL USING (auth.jwt() ->> 'role' = 'service_role');

-- =====================================================
-- DONE! Your 7 tables are ready!
-- =====================================================
