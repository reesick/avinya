-- =====================================================
-- EduTube Row Level Security Policies
-- =====================================================

-- Enable RLS on all tables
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
