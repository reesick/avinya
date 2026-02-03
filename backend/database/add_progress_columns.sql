-- Add missing columns required for progress analytics
DO $$
BEGIN
    -- quiz_results.topic
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_name = 'quiz_results' AND column_name = 'topic'
    ) THEN
        ALTER TABLE quiz_results ADD COLUMN topic VARCHAR(100);
        CREATE INDEX IF NOT EXISTS idx_quiz_results_topic ON quiz_results(topic);
    END IF;

    -- quiz_results.difficulty
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_name = 'quiz_results' AND column_name = 'difficulty'
    ) THEN
        ALTER TABLE quiz_results ADD COLUMN difficulty VARCHAR(20);
    END IF;

    -- quiz_results.created_at
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_name = 'quiz_results' AND column_name = 'created_at'
    ) THEN
        ALTER TABLE quiz_results ADD COLUMN created_at TIMESTAMPTZ DEFAULT NOW();
        CREATE INDEX IF NOT EXISTS idx_quiz_results_created_at ON quiz_results(created_at DESC);
    END IF;

    -- user_skills.updated_at
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_name = 'user_skills' AND column_name = 'updated_at'
    ) THEN
        ALTER TABLE user_skills ADD COLUMN updated_at TIMESTAMPTZ DEFAULT NOW();
        CREATE INDEX IF NOT EXISTS idx_user_skills_updated_at ON user_skills(updated_at DESC);
    END IF;
END $$;
