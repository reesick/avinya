-- ============================================================================
-- ADAPTIVE LEARNING SYSTEM - DATABASE SCHEMA
-- ============================================================================
-- Purpose: Concept-level progress tracking for personalized learning paths
-- Created: February 2026
-- ============================================================================

-- ============================================================================
-- TABLE: user_concept_progress
-- ============================================================================
-- Tracks mastery level for each concept per user
-- Updated after each quiz submission via XGBoost prediction
-- ============================================================================

CREATE TABLE IF NOT EXISTS user_concept_progress (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES user_profiles(id) ON DELETE CASCADE,
  topic VARCHAR(100) NOT NULL,
  concept VARCHAR(150) NOT NULL,
  
  -- Mastery Score (0.0 to 1.0)
  -- Represents user's understanding level for this concept
  -- <0.4 = WEAK, 0.4-0.7 = LEARNING, >0.7 = MASTERED
  mastery_score DECIMAL(3,2) NOT NULL DEFAULT 0.0,
  
  -- Confidence Score (0.0 to 1.0)
  -- Represents confidence in the mastery prediction
  -- Higher = more certain based on quiz data
  confidence_score DECIMAL(3,2) NOT NULL DEFAULT 0.0,
  
  -- Attempt Tracking
  total_attempts INTEGER NOT NULL DEFAULT 1,
  correct_attempts INTEGER NOT NULL DEFAULT 0,
  recent_accuracy DECIMAL(3,2) NOT NULL DEFAULT 0.0, -- Last 3 attempts accuracy
  
  -- Temporal Tracking
  first_seen_at TIMESTAMP DEFAULT NOW(),
  last_updated TIMESTAMP DEFAULT NOW(),
  last_quiz_date TIMESTAMP,
  
  -- Learning Velocity
  -- Positive = improving, Negative = declining, 0 = stable
  learning_velocity DECIMAL(3,2) DEFAULT 0.0,
  
  -- Learning State (computed field for caching)
  -- WEAK (< 0.4), LEARNING (0.4-0.7), MASTERED (> 0.7)
  learning_state VARCHAR(20) NOT NULL DEFAULT 'WEAK',
  
  -- Metadata
  tags JSONB DEFAULT '{}'::JSONB, -- Additional tags for this concept
  notes TEXT, -- Teaching notes or learner notes
  
  -- XGBoost Features Cache
  -- For fast re-computation without querying quiz_results repeatedly
  xgb_features_cache JSONB,
  last_feature_extraction_date TIMESTAMP,
  
  UNIQUE(user_id, topic, concept),
  CHECK (mastery_score >= 0.0 AND mastery_score <= 1.0),
  CHECK (confidence_score >= 0.0 AND confidence_score <= 1.0)
);

-- ============================================================================
-- INDEXES FOR PERFORMANCE
-- ============================================================================

-- User-specific queries (fetch all concepts for a user)
CREATE INDEX IF NOT EXISTS idx_user_concept_progress_user_id 
  ON user_concept_progress(user_id);

-- Topic-level aggregations (get all concepts in a topic)
CREATE INDEX IF NOT EXISTS idx_user_concept_progress_topic 
  ON user_concept_progress(user_id, topic);

-- Learning state filtering (find WEAK concepts)
CREATE INDEX IF NOT EXISTS idx_user_concept_progress_learning_state 
  ON user_concept_progress(user_id, learning_state);

-- Temporal queries (recent updates)
CREATE INDEX IF NOT EXISTS idx_user_concept_progress_last_updated 
  ON user_concept_progress(user_id, last_updated DESC);

-- Combined filter: user + state + mastery (for recommendations)
CREATE INDEX IF NOT EXISTS idx_user_concept_progress_mastery_state 
  ON user_concept_progress(user_id, learning_state, mastery_score);

-- ============================================================================
-- TABLE: concept_topic_mapping
-- ============================================================================
-- Maps concepts to topics and related videos
-- Pre-computed from quizzes table for fast lookups
-- ============================================================================

CREATE TABLE IF NOT EXISTS concept_topic_mapping (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  concept VARCHAR(150) NOT NULL,
  topic VARCHAR(100) NOT NULL,
  
  -- Videos that teach this concept
  video_ids UUID[] NOT NULL DEFAULT '{}',
  
  -- Difficulty progression for this concept
  beginner_video_ids UUID[] DEFAULT '{}',
  intermediate_video_ids UUID[] DEFAULT '{}',
  advanced_video_ids UUID[] DEFAULT '{}',
  
  -- Related concepts (prerequisites or next topics)
  prerequisite_concepts TEXT[] DEFAULT '{}',
  next_concepts TEXT[] DEFAULT '{}',
  
  -- Metadata
  description TEXT,
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW(),
  
  UNIQUE(concept, topic)
);

-- ============================================================================
-- INDEXES FOR CONCEPT MAPPING
-- ============================================================================

CREATE INDEX IF NOT EXISTS idx_concept_topic_mapping_concept 
  ON concept_topic_mapping(concept);

CREATE INDEX IF NOT EXISTS idx_concept_topic_mapping_topic 
  ON concept_topic_mapping(topic);

-- ============================================================================
-- TABLE: concept_prerequisites
-- ============================================================================
-- DAG (Directed Acyclic Graph) of concept dependencies
-- Used for adaptive sequencing (before mastering B, user should master A)
-- ============================================================================

CREATE TABLE IF NOT EXISTS concept_prerequisites (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  prerequisite_concept VARCHAR(150) NOT NULL,
  dependent_concept VARCHAR(150) NOT NULL,
  topic VARCHAR(100) NOT NULL,
  
  -- Strength of dependency (0.0-1.0)
  -- 1.0 = must know this before, 0.5 = helpful to know
  dependency_strength DECIMAL(2,1) NOT NULL DEFAULT 1.0,
  
  created_at TIMESTAMP DEFAULT NOW(),
  
  UNIQUE(prerequisite_concept, dependent_concept, topic),
  CHECK (dependency_strength >= 0.0 AND dependency_strength <= 1.0)
);

CREATE INDEX IF NOT EXISTS idx_concept_prerequisites_dependent 
  ON concept_prerequisites(dependent_concept, topic);

-- ============================================================================
-- TABLE: adaptive_recommendations_log
-- ============================================================================
-- Log of recommendations shown to users for A/B testing and improvement
-- Tracks which recommendations were clicked/completed
-- ============================================================================

CREATE TABLE IF NOT EXISTS adaptive_recommendations_log (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES user_profiles(id) ON DELETE CASCADE,
  video_id UUID NOT NULL REFERENCES videos(id) ON DELETE CASCADE,
  
  -- Scoring breakdown
  interest_score DECIMAL(3,2),
  progress_need_score DECIMAL(3,2),
  collaborative_score DECIMAL(3,2),
  exploration_score DECIMAL(3,2),
  final_score DECIMAL(5,3),
  
  -- Ranking
  rank_position INTEGER,
  was_clicked BOOLEAN DEFAULT FALSE,
  was_completed BOOLEAN DEFAULT FALSE,
  time_to_click INTEGER, -- seconds until clicked
  
  -- Related concepts
  target_concepts TEXT[] DEFAULT '{}',
  
  created_at TIMESTAMP DEFAULT NOW(),
  completed_at TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_adaptive_recommendations_log_user_id 
  ON adaptive_recommendations_log(user_id, created_at DESC);

-- ============================================================================
-- MIGRATION GUARD (for existing tables)
-- ============================================================================
-- If user_concept_progress already exists, ensure learning_state column exists
ALTER TABLE user_concept_progress
  ADD COLUMN IF NOT EXISTS learning_state VARCHAR(20) NOT NULL DEFAULT 'WEAK';
-- Ensure learning_velocity column exists
ALTER TABLE user_concept_progress
  ADD COLUMN IF NOT EXISTS learning_velocity DECIMAL(3,2) DEFAULT 0.0;


CREATE OR REPLACE VIEW user_concept_summary AS
SELECT 
  ucp.user_id,
  ucp.topic,
  COUNT(*) as total_concepts,
  SUM(CASE WHEN ucp.learning_state = 'MASTERED' THEN 1 ELSE 0 END) as mastered_count,
  SUM(CASE WHEN ucp.learning_state = 'LEARNING' THEN 1 ELSE 0 END) as learning_count,
  SUM(CASE WHEN ucp.learning_state = 'WEAK' THEN 1 ELSE 0 END) as weak_count,
  AVG(ucp.mastery_score) as avg_mastery,
  AVG(ucp.learning_velocity) as avg_velocity
FROM user_concept_progress ucp
GROUP BY ucp.user_id, ucp.topic;

-- Find weak concepts that need intervention
CREATE OR REPLACE VIEW weak_concepts_per_user AS
SELECT 
  user_id,
  topic,
  concept,
  mastery_score,
  total_attempts,
  correct_attempts,
  learning_velocity,
  last_updated
FROM user_concept_progress
WHERE learning_state = 'WEAK'
ORDER BY mastery_score ASC, last_updated ASC;

-- ============================================================================
-- PERMISSIONS (Row-Level Security)
-- ============================================================================
-- Note: Enable RLS in Supabase UI and apply these policies

-- Users can only see their own progress
-- ALTER TABLE user_concept_progress ENABLE ROW LEVEL SECURITY;
-- CREATE POLICY "Users can view own concept progress"
--   ON user_concept_progress
--   FOR SELECT
--   USING (user_id = auth.uid());

-- Users can only update their own progress (but not directly - via API)
-- CREATE POLICY "Progress updates via API only"
--   ON user_concept_progress
--   FOR UPDATE
--   USING (false); -- All updates must go through API

-- ============================================================================
-- MIGRATION INSTRUCTIONS
-- ============================================================================
-- To apply these schemas to Supabase:
--
-- 1. Go to Supabase Dashboard → SQL Editor
-- 2. Create a new query
-- 3. Copy all content from this file
-- 4. Execute
-- 5. Verify tables were created
--
-- For local development with psql:
-- psql -h localhost -U postgres -d avinya -f adaptive_learning_schema.sql
-- ============================================================================
