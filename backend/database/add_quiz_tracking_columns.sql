-- Migration: Add progress tracking columns to quiz_results table
-- Run this in Supabase SQL Editor if the table already exists

-- Add new columns for better progress tracking
ALTER TABLE quiz_results 
ADD COLUMN IF NOT EXISTS topic VARCHAR(100),
ADD COLUMN IF NOT EXISTS difficulty VARCHAR(20),
ADD COLUMN IF NOT EXISTS attempt_number INTEGER DEFAULT 1,
ADD COLUMN IF NOT EXISTS performance_level VARCHAR(20);

-- Add indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_quiz_results_topic ON quiz_results(topic);
CREATE INDEX IF NOT EXISTS idx_quiz_results_user_topic ON quiz_results(user_id, topic, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_quiz_results_performance_level ON quiz_results(performance_level);

-- Add comments
COMMENT ON COLUMN quiz_results.topic IS 'Video topic/category for tracking performance by subject';
COMMENT ON COLUMN quiz_results.difficulty IS 'Difficulty level for this quiz attempt';
COMMENT ON COLUMN quiz_results.attempt_number IS 'Which attempt for this quiz (allows retakes)';
COMMENT ON COLUMN quiz_results.performance_level IS 'Calculated performance: excellent/good/average/needs_improvement';

-- Backfill existing records with default values
UPDATE quiz_results 
SET topic = 'General' 
WHERE topic IS NULL;

UPDATE quiz_results 
SET difficulty = 'intermediate' 
WHERE difficulty IS NULL;

UPDATE quiz_results 
SET performance_level = CASE 
    WHEN score >= 85 THEN 'excellent'
    WHEN score >= 70 THEN 'good'
    WHEN score >= 55 THEN 'average'
    ELSE 'needs_improvement'
END
WHERE performance_level IS NULL;

-- Update attempt_number based on existing data
WITH numbered_attempts AS (
    SELECT 
        id,
        ROW_NUMBER() OVER (PARTITION BY quiz_id, user_id ORDER BY created_at) as attempt_num
    FROM quiz_results
)
UPDATE quiz_results qr
SET attempt_number = na.attempt_num
FROM numbered_attempts na
WHERE qr.id = na.id AND qr.attempt_number IS NULL;
