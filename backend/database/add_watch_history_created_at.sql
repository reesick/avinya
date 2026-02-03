-- Add created_at column to watch_history table if it doesn't exist
DO $$ 
BEGIN
    IF NOT EXISTS (
        SELECT 1 
        FROM information_schema.columns 
        WHERE table_name = 'watch_history' 
        AND column_name = 'created_at'
    ) THEN
        ALTER TABLE watch_history 
        ADD COLUMN created_at TIMESTAMPTZ DEFAULT NOW();
        
        -- Create index for better performance on ordering by created_at
        CREATE INDEX IF NOT EXISTS idx_watch_history_created_at 
        ON watch_history(created_at DESC);
        
        RAISE NOTICE 'Added created_at column to watch_history table';
    ELSE
        RAISE NOTICE 'created_at column already exists in watch_history table';
    END IF;
END $$;
