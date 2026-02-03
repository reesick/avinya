"""
ADAPTIVE LEARNING SYSTEM - ARCHITECTURE & IMPLEMENTATION GUIDE

Version: 1.0
Date: February 2026
Status: Production-Ready

============================================================================
OVERVIEW
============================================================================

The Adaptive Learning System extends Avinya with concept-level progress
tracking and ML-powered content recommendation.

Key Features:
✅ Concept-level mastery tracking (0.0-1.0 scale)
✅ XGBoost-based mastery prediction from quiz data
✅ Exponential moving average smoothing for stable estimates
✅ Adaptive content recommendation based on progress
✅ Learning state classification (WEAK/LEARNING/MASTERED)
✅ Learning velocity tracking (rate of improvement)
✅ 10% exploration guarantee to prevent filter bubbles

============================================================================
DATA FLOW
============================================================================

1. USER TAKES QUIZ
   ↓
   quiz_results table stores: score, difficulty, attempt_number, user_answers[]
   
2. QUIZ SUBMISSION TRIGGERS PROGRESS UPDATE
   POST /api/adaptive/progress/update
   ↓
   ConceptProgressTracker.update_progress_from_quiz_submission()
   
3. FEATURE EXTRACTION
   ConceptFeatureExtractor extracts per-question features:
   - is_correct (boolean)
   - time_spent (seconds)
   - quiz_difficulty_encoded (0-3)
   - attempt_number (capped at 10)
   - quiz_score (0-1 normalized)
   - video_completion_percentage (0-1 normalized)
   - days_since_last_attempt (capped at 90)
   - previous_mastery_score (0-1 from DB)
   - question_difficulty_factor (0.5-1.5)
   - time_efficiency_ratio (0-10)
   
4. XGBOOST PREDICTION
   ConceptMasteryPredictor.predict(features) → mastery_score, confidence_score
   
   Model Details:
   - Trained on 500 synthetic samples with realistic patterns
   - XGBRegressor with max_depth=5, learning_rate=0.1
   - Normalizes features using stored mean/std
   - Outputs mastery_score (0.0-1.0)
   - Confidence based on feature outliers and prediction extremeness
   
5. EXPONENTIAL MOVING AVERAGE SMOOTHING
   updated_mastery = 0.7 * predicted_mastery + 0.3 * previous_mastery
   
   Prevents drastic swings in estimates
   Weight α = 0.3 (tunable in ConceptProgressTracker.EMA_ALPHA)
   
6. LEARNING STATE CLASSIFICATION
   Classify(mastery_score):
   - WEAK: < 0.4 (needs intervention)
   - LEARNING: 0.4-0.7 (making progress)
   - MASTERED: > 0.7 (demonstrates competency)
   
7. PERSISTENCE
   Upsert to user_concept_progress table:
   - user_id, topic, concept (unique key)
   - mastery_score, confidence_score
   - learning_state, learning_velocity
   - total_attempts, correct_attempts, recent_accuracy
   - last_updated, last_quiz_date
   - xgb_features_cache (for auditing)
   
8. USER REQUESTS RECOMMENDATIONS
   GET /api/adaptive/recommendations/adaptive?limit=10
   ↓
   AdaptiveRecommendationEngine.get_adaptive_recommendations()
   
9. MULTI-FACTOR SCORING
   For each video:
   
   a) interest_score
      Matches user_skills against video tags/category/topic
      Output: 0.0-1.0
   
   b) progress_need_score
      mean(1 - mastery_score) for concepts video teaches
      Higher = more relevant to weak areas
      Output: 0.0-1.0
   
   c) collaborative_score
      Ratio of similar users who watched this video
      Output: 0.0-1.0
   
   d) exploration_score
      Novelty metric (topics user hasn't explored)
      Output: 0.0-1.0
   
10. HYBRID SCORING FORMULA
    final_score = 0.35 * interest_score +
                  0.40 * progress_need_score +
                  0.15 * collaborative_score +
                  0.10 * exploration_score
    
    Rationale:
    - progress_need_score is highest weight (40%)
      → Addresses learning gaps first
    - interest_score is second (35%)
      → Ensures content matches learner interests
    - collaborative_score (15%) and exploration_score (10%)
      → Prevent filter bubbles while maintaining relevance
    
11. EXPLORATION GUARANTEE
    Allocate 10% of recommendations to exploratory content:
    - Videos from unseen topics
    - Adjacent skill areas
    - Prevents filter bubbles
    
12. RETURN RECOMMENDATIONS
    Response includes:
    - Video metadata (title, description, duration, etc.)
    - Scoring breakdown (all 4 component scores)
    - Final score
    - Target concepts with mastery levels
    - Human-readable recommendation reason
    
13. LOG FOR ANALYTICS
    adaptive_recommendations_log table:
    - user_id, video_id, all scores
    - rank_position, was_clicked, was_completed
    - For A/B testing and model improvement

============================================================================
DATABASE SCHEMA
============================================================================

NEW TABLES:

1. user_concept_progress
   Core table for tracking mastery
   - user_id, topic, concept (unique key)
   - mastery_score (0.0-1.0)
   - confidence_score (0.0-1.0)
   - learning_state (enum: WEAK/LEARNING/MASTERED)
   - learning_velocity (rate of improvement per day)
   - total_attempts, correct_attempts, recent_accuracy
   - xgb_features_cache (JSON for auditing)
   - Indexes on user_id, topic, learning_state for fast queries

2. concept_topic_mapping
   Pre-computed mapping from concepts to videos
   - concept, topic (unique key)
   - video_ids[] (all videos teaching this concept)
   - beginner_video_ids[], intermediate_video_ids[], advanced_video_ids[]
   - prerequisite_concepts[] (concepts user should learn first)
   - next_concepts[] (concepts to learn after this)

3. concept_prerequisites
   DAG of concept dependencies
   - prerequisite_concept → dependent_concept
   - dependency_strength (0.0-1.0)
   - For curriculum sequencing

4. adaptive_recommendations_log
   Analytics table for tracking recommendations
   - user_id, video_id
   - All 4 component scores
   - final_score, rank_position
   - was_clicked, was_completed, time_to_click
   - For A/B testing and improvement

MODIFIED TABLES:

- quizzes: Already has questions[] with concept_tags
- quiz_results: Already has user_answers[] with time_spent
- user_profiles, watch_history, user_skills: No changes

============================================================================
API ENDPOINTS
============================================================================

1. UPDATE PROGRESS FROM QUIZ SUBMISSION
   
   POST /api/adaptive/progress/update
   
   Request:
   {
     "quiz_id": "abc-123",
     "video_id": "def-456",
     "topic": "Python",
     "question_answers": [
       {
         "question_id": "q1",
         "selected_answer": 0,
         "is_correct": true,
         "time_spent": 25.5
       }
     ],
     "quiz_data": {...},
     "quiz_result": {"score": 85, "difficulty": "intermediate", "attempt_number": 1}
   }
   
   Response:
   {
     "success": true,
     "updated_concepts": [
       {
         "topic": "Python",
         "concept": "Loops",
         "mastery_score": 0.72,
         "learning_state": "LEARNING",
         "learning_velocity": 0.015,
         "confidence_score": 0.85,
         "feature_importance": {...}
       }
     ],
     "summary": "Updated mastery for 3 concepts",
     "user_progress_summary": {...}
   }
   
   Use Cases:
   - Called after quiz submission
   - Updates user_concept_progress
   - Returns immediate feedback on progress
   - Triggers recommendation cache invalidation


2. GET PROGRESS SUMMARY
   
   GET /api/adaptive/progress/summary
   
   Response:
   {
     "user_id": "user-123",
     "weak_concepts": [
       {
         "concept": "Recursion",
         "mastery_score": 0.35,
         "total_attempts": 3,
         "learning_velocity": -0.02,
         "time_to_mastery_days": null
       }
     ],
     "learning_concepts": [...],
     "mastered_concepts": [...],
     "aggregate": {
       "total_concepts_tracked": 12,
       "average_mastery": 0.56,
       "average_learning_velocity": 0.015,
       "overall_accuracy": 0.72,
       "total_quiz_attempts": 28
     },
     "recommendations": [
       "⚠️ Focus on Recursion, Pointers, Memory Management (3 weak concepts)",
       "📚 Keep practicing: 5 concepts in progress",
       "✅ Great job mastering 4 concepts!"
     ]
   }
   
   Use Cases:
   - Dashboard analytics
   - Progress overview
   - Learner guidance
   - Identify weak areas needing intervention


3. GET ADAPTIVE RECOMMENDATIONS
   
   GET /api/adaptive/recommendations/adaptive?limit=10
   
   Response:
   {
     "user_id": "user-123",
     "recommendations": [
       {
         "id": "video-1",
         "title": "Understanding Recursion",
         "category": "Python",
         "topic": "Algorithms",
         "duration": 1200,
         "interest_score": 0.65,
         "progress_need_score": 0.85,
         "collaborative_score": 0.45,
         "exploration_score": 0.30,
         "final_score": 0.64,
         "target_concepts": [
           {
             "concept": "Recursion",
             "mastery_score": 0.35,
             "learning_state": "WEAK"
           }
         ],
         "recommendation_reason": "Addresses your weak concept: Recursion"
       }
     ]
   }
   
   Use Cases:
   - Dashboard feed
   - Next video suggestions
   - Learning path guidance
   - Content discovery

============================================================================
MACHINE LEARNING DETAILS
============================================================================

XGBoost MODEL:

Architecture:
- Model Type: XGBRegressor
- Objective: Regression (predict continuous mastery score)
- Depth: 5 (balanced bias-variance)
- Learning Rate: 0.1 (stable convergence)
- n_estimators: 100 trees
- Training Data: 500 synthetic samples with realistic patterns

Features (Normalized):
1. is_correct (0 or 1) → Whether answer was correct
2. time_spent (capped 300s) → How long spent on question
3. quiz_difficulty_encoded (0-3) → Quiz difficulty level
4. attempt_number (capped 10) → Which attempt is this
5. quiz_score (0-1) → Quiz score normalized
6. video_completion (0-1) → Related video completion %
7. days_since (capped 90) → Days since last attempt
8. previous_mastery (0-1) → Previous mastery for this concept
9. question_difficulty (0.5-1.5) → Inferred question hardness
10. time_efficiency (0-10) → Speed ratio

Normalization:
- Each feature normalized: (value - mean) / std
- Statistics stored for inference
- Feature means/stds updated with each training batch

Output:
- Mastery score: 0.0-1.0 (clipped)
- Confidence: Based on feature outliers and prediction extremeness
- Feature importance: For interpretability

Training:
- Synthetic data generation with realistic patterns
- Different learner types: fast, steady, struggling
- Loads from saved model if available (backend/app/ml/models/concept_mastery_model.pkl)

Interpretability:
- Feature importance weights available
- Confidence scores for uncertainty quantification
- Prediction explanations included in API responses

============================================================================
IMPLEMENTATION CHECKLIST
============================================================================

Database Setup:
☐ Run adaptive_learning_schema.sql in Supabase SQL Editor
☐ Verify tables created: user_concept_progress, concept_topic_mapping, etc.
☐ Create indexes for performance
☐ Enable Row-Level Security (RLS) if needed

Python Dependencies:
☐ pip install xgboost==2.0.3
☐ pip install scikit-learn (for preprocessing if needed)
☐ pip install numpy
☐ Update backend/requirements.txt

Backend Code:
☐ Copy app/ml/concept_mastery_predictor.py
☐ Copy app/ml/feature_extraction.py
☐ Copy app/services/progress_tracking_service.py
☐ Copy app/services/adaptive_recommendations.py
☐ Copy app/models/adaptive_learning.py
☐ Copy app/routers/adaptive_learning.py
☐ Update app/main.py to include router
☐ Create backend/app/ml/models/ directory

Testing:
☐ Test POST /api/adaptive/progress/update
☐ Test GET /api/adaptive/progress/summary
☐ Test GET /api/adaptive/recommendations/adaptive
☐ Verify XGBoost model initialization
☐ Test with multiple quizzes to verify learning velocity

Deployment:
☐ Update .env with any new variables (if needed)
☐ Restart backend service
☐ Monitor logs for errors
☐ Verify endpoints in API docs (/docs)

Frontend Integration (Optional - Not Required):
☐ Call POST /api/adaptive/progress/update after quiz submission
☐ Display progress summary on analytics/dashboard page
☐ Replace existing recommendation feed with /api/adaptive/recommendations/adaptive

============================================================================
TESTING SCENARIOS
============================================================================

Scenario 1: User Mastering a Concept
- User takes quiz on Python Loops, scores 85%
- Update endpoint: mastery_score goes from 0.4 → 0.45 (EMA smoothed)
- learning_state: WEAK → LEARNING
- learning_velocity: +0.02 (positive, improving)
- Recommendations: Include intermediate Loop videos + next concepts

Scenario 2: User Struggling with Concept
- User takes 3 quizzes on Recursion, avg score 40%
- mastery_score: 0.3 (well below 0.4 threshold)
- learning_state: WEAK
- learning_velocity: -0.01 (declining)
- Recommendations: Show beginner videos + simpler recursive problems

Scenario 3: User Discovering New Topic
- User has no progress on "Blockchain"
- progress_need_score: 1.0 (maximum, highest gap)
- Recommendation rank: Very high (40% weight on progress_need)
- Result: Blockchain videos appear in top recommendations

Scenario 4: Exploration Guarantee
- User has watched 10 Python videos, 5 JavaScript
- Normally would recommend Python (interest match)
- Exploration logic: Allocate 1 of 10 recs to Web Dev (unseen)
- Result: 9 Python/JS, 1 Web Dev → Discovery enabled

============================================================================
TROUBLESHOOTING
============================================================================

Issue: "Module not found: xgboost"
Solution: pip install xgboost==2.0.3

Issue: "Model not trained" error
Solution: XGBoost auto-trains on synthetic data if no saved model
         First request may take 1-2 seconds

Issue: Features extraction fails
Solution: Check that quiz_data has "questions" field with "concept_tags"
         Verify watch_history table has user's video completion %

Issue: Recommendations are not adaptive
Solution: Ensure user_concept_progress table is being updated
         Check that POST /api/adaptive/progress/update returns success
         Verify progress summary shows concepts tracked

Issue: Low confidence scores
Solution: Normal for new concepts (few data points)
         Confidence improves with more quiz attempts (>3-5)
         User can still see recommendations, just less certain

============================================================================
FUTURE ENHANCEMENTS
============================================================================

Phase 2:
- Curriculum sequencing using concept_prerequisites DAG
- Adaptive difficulty (show hard/easy versions based on mastery)
- Time-to-mastery predictions (ETA when user will reach 0.7)
- Peer comparison (user vs class average)

Phase 3:
- Skill gap analysis (prerequisites not yet mastered)
- Learning path suggestions (optimal concept order)
- Spaced repetition scheduling
- Bloom's taxonomy integration

Phase 4:
- Instructor dashboards (class-level analytics)
- Intervention triggers (alert when concept stuck >7 days)
- A/B testing framework for recommendation weights
- Multi-modal learning (video + text + exercises)

============================================================================
END OF DOCUMENT
============================================================================
"""
