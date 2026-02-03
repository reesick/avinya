-- Quiz Tables Schema for Supabase

-- 1. Quizzes Table
CREATE TABLE IF NOT EXISTS quizzes (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    video_id UUID NOT NULL REFERENCES videos(id) ON DELETE CASCADE,
    questions JSONB NOT NULL,
    difficulty VARCHAR(20) DEFAULT 'intermediate',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Index for faster video lookups
CREATE INDEX IF NOT EXISTS idx_quizzes_video_id ON quizzes(video_id);

-- 2. Quiz Results Table
CREATE TABLE IF NOT EXISTS quiz_results (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    quiz_id UUID NOT NULL REFERENCES quizzes(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES user_profiles(id) ON DELETE CASCADE,
    score DECIMAL(5, 2) NOT NULL CHECK (score >= 0 AND score <= 100),
    correct_answers INTEGER NOT NULL,
    total_questions INTEGER NOT NULL,
    time_taken INTEGER NOT NULL, -- in seconds
    answers JSONB NOT NULL, -- array of user's selected answer indices
    topic VARCHAR(100), -- topic/category for performance tracking by subject
    difficulty VARCHAR(20), -- difficulty level for this attempt
    attempt_number INTEGER DEFAULT 1, -- which attempt for this quiz (allows retakes)
    performance_level VARCHAR(20), -- calculated: excellent/good/average/needs_improvement
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Indexes for faster queries
CREATE INDEX IF NOT EXISTS idx_quiz_results_quiz_id ON quiz_results(quiz_id);
CREATE INDEX IF NOT EXISTS idx_quiz_results_user_id ON quiz_results(user_id);
CREATE INDEX IF NOT EXISTS idx_quiz_results_created_at ON quiz_results(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_quiz_results_topic ON quiz_results(topic);
CREATE INDEX IF NOT EXISTS idx_quiz_results_user_topic ON quiz_results(user_id, topic, created_at DESC);

-- Enable Row Level Security (RLS)
ALTER TABLE quizzes ENABLE ROW LEVEL SECURITY;
ALTER TABLE quiz_results ENABLE ROW LEVEL SECURITY;

-- RLS Policies for quizzes
-- Allow all authenticated users to read quizzes
CREATE POLICY "Allow authenticated users to read quizzes"
    ON quizzes FOR SELECT
    TO authenticated
    USING (true);

-- Allow authenticated users to insert quizzes (for auto-generation)
CREATE POLICY "Allow authenticated users to create quizzes"
    ON quizzes FOR INSERT
    TO authenticated
    WITH CHECK (true);

-- RLS Policies for quiz_results
-- Users can read their own quiz results
CREATE POLICY "Users can read own quiz results"
    ON quiz_results FOR SELECT
    TO authenticated
    USING (user_id IN (
        SELECT id FROM user_profiles WHERE user_id = auth.uid()
    ));

-- Users can insert their own quiz results
CREATE POLICY "Users can insert own quiz results"
    ON quiz_results FOR INSERT
    TO authenticated
    WITH CHECK (user_id IN (
        SELECT id FROM user_profiles WHERE user_id = auth.uid()
    ));

-- Comments for documentation
COMMENT ON TABLE quizzes IS 'Stores quiz questions generated for each video';
COMMENT ON TABLE quiz_results IS 'Stores user quiz submissions and scores';

COMMENT ON COLUMN quizzes.questions IS 'JSONB array of question objects with text, options, correctAnswer, explanation';
COMMENT ON COLUMN quiz_results.answers IS 'JSONB array of user selected answer indices';
COMMENT ON COLUMN quiz_results.time_taken IS 'Total time taken to complete quiz in seconds';
