-- Add missing columns to quizzes table
ALTER TABLE quizzes 
ADD COLUMN IF NOT EXISTS difficulty VARCHAR(20) DEFAULT 'intermediate',
ADD COLUMN IF NOT EXISTS topic VARCHAR(100);

-- Add comment
COMMENT ON COLUMN quizzes.difficulty IS 'Difficulty level: beginner, intermediate, advanced';
COMMENT ON COLUMN quizzes.topic IS 'Topic/category for this quiz';
