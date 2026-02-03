-- Add created_at column to quiz_results table if it doesn't exist

DO $$ 
BEGIN
    -- Add created_at column if it doesn't exist
    IF NOT EXISTS (
        SELECT 1 
        FROM information_schema.columns 
        WHERE table_name = 'quiz_results' 
        AND column_name = 'created_at'
    ) THEN
        ALTER TABLE quiz_results 
        ADD COLUMN created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW();
        
        -- Create index if it doesn't exist
        CREATE INDEX IF NOT EXISTS idx_quiz_results_created_at ON quiz_results(created_at DESC);
        
        RAISE NOTICE 'Added created_at column to quiz_results table';
    ELSE
        RAISE NOTICE 'created_at column already exists in quiz_results table';
    END IF;
END $$;
