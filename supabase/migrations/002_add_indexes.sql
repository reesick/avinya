-- =====================================================
-- EduTube Database Indexes
-- Section 10 from EDUTUBE_PROJECT_DOCUMENTATION.md
-- =====================================================

-- Videos indexes
CREATE INDEX idx_videos_category ON videos(category);
CREATE INDEX idx_videos_difficulty ON videos(difficulty);
CREATE INDEX idx_videos_tags ON videos USING GIN(tags);

-- User profiles indexes
CREATE INDEX idx_user_profiles_user_id ON user_profiles(user_id);

-- Interactions indexes
CREATE INDEX idx_interactions_user ON user_video_interactions(user_id);
CREATE INDEX idx_interactions_video ON user_video_interactions(video_id);
CREATE INDEX idx_interactions_engagement ON user_video_interactions(engagement_score DESC);
CREATE UNIQUE INDEX idx_user_video_unique ON user_video_interactions(user_id, video_id);

-- Quizzes indexes
CREATE INDEX idx_quizzes_video ON quizzes(video_id);

-- Quiz results indexes
CREATE INDEX idx_quiz_results_user ON quiz_results(user_id);
CREATE INDEX idx_quiz_results_video ON quiz_results(video_id);
CREATE INDEX idx_quiz_results_weak_topics ON quiz_results USING GIN(weak_topics);

-- Roadmaps indexes
CREATE INDEX idx_roadmaps_user ON roadmaps(user_id);
CREATE INDEX idx_roadmaps_progress ON roadmaps(progress);

-- Recommendations cache indexes
CREATE INDEX idx_rec_cache_user ON recommendations_cache(user_id);
CREATE INDEX idx_rec_cache_expires ON recommendations_cache(expires_at);
