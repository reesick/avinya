# Adaptive Learning System - Testing Checklist

## Pre-Flight Checks

- [ ] Backend running on port 8000
- [ ] Supabase database accessible
- [ ] Python 3.9+ with xgboost installed
- [ ] All 4 new tables created in database
- [ ] Test user account exists

---

## Database Schema Verification

Run these queries in Supabase SQL Editor:

### Check Tables Exist
```sql
SELECT table_name 
FROM information_schema.tables 
WHERE table_schema = 'public' 
  AND table_name IN (
    'user_concept_progress',
    'concept_topic_mapping',
    'concept_prerequisites',
    'adaptive_recommendations_log'
  );
```
- [ ] Returns 4 rows

### Check Indexes Exist
```sql
SELECT indexname 
FROM pg_indexes 
WHERE tablename = 'user_concept_progress';
```
- [ ] Returns at least 5 indexes

### Check Columns in user_concept_progress
```sql
SELECT column_name, data_type 
FROM information_schema.columns 
WHERE table_name = 'user_concept_progress';
```
- [ ] mastery_score (numeric)
- [ ] confidence_score (numeric)
- [ ] learning_state (character varying)
- [ ] learning_velocity (numeric)
- [ ] xgb_features_cache (jsonb)

---

## Backend Health Checks

### 1. Service Startup
```bash
cd backend
uvicorn app.main:app --reload
```
**Expected in logs:**
- [ ] `INFO: Concept mastery predictor initialized`
- [ ] `INFO: Application startup complete`
- [ ] No errors or warnings

### 2. Health Endpoint
```bash
curl http://localhost:8000/api/adaptive/health
```
**Expected response:**
```json
{
  "status": "healthy",
  "predictor": "ready"
}
```
- [ ] Status is "healthy"
- [ ] Predictor is "ready" (not "training" or "error")

### 3. API Documentation
Open: http://localhost:8000/docs

**Check for sections:**
- [ ] adaptive-learning section exists
- [ ] POST /api/adaptive/progress/update
- [ ] GET /api/adaptive/progress/summary
- [ ] GET /api/adaptive/recommendations/adaptive

---

## XGBoost Model Verification

### Check Model File
```bash
ls -lh backend/app/ml/models/concept_mastery_model.pkl
```
- [ ] File exists
- [ ] Size > 10KB

### Test Predictor Directly
```python
from app.ml.concept_mastery_predictor import get_predictor

predictor = get_predictor()
print(f"Trained: {predictor.is_trained}")
print(f"Features: {predictor.FEATURE_NAMES}")

# Test prediction
features = {
    'is_correct': 1.0,
    'time_spent': 30.0,
    'quiz_difficulty_encoded': 1.0,
    'attempt_number': 1.0,
    'quiz_score': 0.85,
    'video_completion_percentage': 1.0,
    'days_since_last_attempt': 0.0,
    'previous_mastery_score': 0.5,
    'question_difficulty_factor': 1.0,
    'time_efficiency_ratio': 3.33
}

mastery, confidence, importance = predictor.predict(features)
print(f"Mastery: {mastery:.3f}")
print(f"Confidence: {confidence:.3f}")
```
**Expected output:**
- [ ] Trained: True
- [ ] Mastery: 0.5-0.9 (reasonable range)
- [ ] Confidence: 0.5-1.0
- [ ] Feature importance dict printed

---

## End-to-End Flow Testing

### Scenario 1: First Quiz Submission

#### Step 1: User Takes Quiz
Use existing quiz endpoint to submit a quiz.

#### Step 2: Update Progress
```bash
curl -X POST http://localhost:8000/api/adaptive/progress/update \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{
    "quiz_id": "test-quiz-1",
    "video_id": "test-video-1",
    "topic": "Python",
    "question_answers": [
      {
        "question_id": "q1",
        "selected_answer": 0,
        "is_correct": true,
        "time_spent": 25.5
      },
      {
        "question_id": "q2",
        "selected_answer": 1,
        "is_correct": false,
        "time_spent": 45.0
      }
    ],
    "quiz_data": {
      "topic": "Python",
      "questions": [
        {
          "id": "q1",
          "text": "What is a list?",
          "options": ["A", "B", "C", "D"],
          "correct_answer": 0,
          "concept_tags": ["lists", "data-structures"]
        },
        {
          "id": "q2",
          "text": "What is a tuple?",
          "options": ["A", "B", "C", "D"],
          "correct_answer": 1,
          "concept_tags": ["tuples", "data-structures"]
        }
      ]
    },
    "quiz_result": {
      "score": 50,
      "difficulty": "beginner",
      "attempt_number": 1
    }
  }'
```

**Expected response:**
- [ ] `"success": true`
- [ ] `updated_concepts` array has 1-2 items
- [ ] Each concept has `mastery_score` between 0.0-1.0
- [ ] `learning_state` is one of WEAK/LEARNING/MASTERED
- [ ] `confidence_score` between 0.0-1.0

**Check database:**
```sql
SELECT * FROM user_concept_progress WHERE user_id = 'YOUR_USER_ID';
```
- [ ] At least 1 row inserted
- [ ] mastery_score populated
- [ ] learning_state populated
- [ ] xgb_features_cache is valid JSON

#### Step 3: Get Progress Summary
```bash
curl http://localhost:8000/api/adaptive/progress/summary \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

**Expected response:**
- [ ] `weak_concepts`, `learning_concepts`, or `mastered_concepts` has items
- [ ] `aggregate.total_concepts_tracked` > 0
- [ ] `aggregate.average_mastery` between 0.0-1.0
- [ ] `recommendations` array has strings

#### Step 4: Get Adaptive Recommendations
```bash
curl "http://localhost:8000/api/adaptive/recommendations/adaptive?limit=5" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

**Expected response:**
- [ ] `recommendations` array has items
- [ ] Each item has `interest_score`, `progress_need_score`, `collaborative_score`, `exploration_score`
- [ ] Each item has `final_score` (weighted combination)
- [ ] `target_concepts` array populated for some videos
- [ ] `recommendation_reason` is human-readable

**Check database:**
```sql
SELECT * FROM adaptive_recommendations_log WHERE user_id = 'YOUR_USER_ID';
```
- [ ] At least 5 rows inserted (1 per recommendation)
- [ ] All scores populated
- [ ] rank_position is sequential (1, 2, 3, ...)

---

### Scenario 2: Improvement Over Time

#### Take Same Quiz Again (Higher Score)
Submit another quiz on same topic with better score (e.g., 80%).

**Expected:**
- [ ] mastery_score increases from previous attempt
- [ ] learning_velocity is positive (improving)
- [ ] learning_state may change (WEAK → LEARNING or LEARNING → MASTERED)

**Verify:**
```sql
SELECT 
  concept,
  mastery_score,
  learning_velocity,
  learning_state
FROM user_concept_progress 
WHERE user_id = 'YOUR_USER_ID'
ORDER BY last_updated DESC;
```
- [ ] mastery_score > previous value
- [ ] learning_velocity > 0

---

### Scenario 3: Multiple Concepts Across Topics

#### Submit quizzes on different topics
- Python quiz (concepts: lists, tuples)
- JavaScript quiz (concepts: arrays, objects)
- React quiz (concepts: components, hooks)

**Expected:**
- [ ] user_concept_progress has 6+ rows (2 concepts × 3 topics)
- [ ] Each topic tracked separately
- [ ] Progress summary shows breakdown by topic

**Verify:**
```sql
SELECT 
  topic,
  COUNT(*) as concept_count,
  AVG(mastery_score) as avg_mastery
FROM user_concept_progress 
WHERE user_id = 'YOUR_USER_ID'
GROUP BY topic;
```
- [ ] Multiple topics appear
- [ ] concept_count reflects number of concepts per topic

---

### Scenario 4: Adaptive Recommendations Change

#### Before improving weak concept:
```bash
curl http://localhost:8000/api/adaptive/recommendations/adaptive?limit=10 \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" > before.json
```

#### Improve weak concept:
Submit 3 quizzes on weak concept, scoring 80%+ each time.

#### After improvement:
```bash
curl http://localhost:8000/api/adaptive/recommendations/adaptive?limit=10 \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" > after.json
```

**Compare:**
```bash
diff before.json after.json
```
- [ ] Different videos appear in top 10
- [ ] Videos targeting weak concept rank lower (or disappear)
- [ ] Advanced videos may appear if concept now MASTERED

---

## Performance Testing

### Load Test: 100 Progress Updates
```python
import asyncio
import time

async def test_load():
    start = time.time()
    tasks = []
    for i in range(100):
        # Submit progress update (mock data)
        task = update_progress_api(...)
        tasks.append(task)
    
    await asyncio.gather(*tasks)
    elapsed = time.time() - start
    print(f"100 updates in {elapsed:.2f}s")
    print(f"Average: {elapsed/100*1000:.1f}ms per update")

asyncio.run(test_load())
```

**Expected:**
- [ ] <10 seconds for 100 updates
- [ ] <100ms average per update
- [ ] No errors or timeouts

---

## Edge Case Testing

### 1. User with No Progress
```bash
# New user who hasn't taken any quizzes
curl http://localhost:8000/api/adaptive/progress/summary \
  -H "Authorization: Bearer NEW_USER_TOKEN"
```
- [ ] Returns empty arrays (not error)
- [ ] `total_concepts_tracked` = 0
- [ ] `recommendations` suggests starting with basics

### 2. Perfect Score (100%)
Submit quiz with all correct answers, very fast time.

**Expected:**
- [ ] mastery_score near 1.0 (0.8-1.0)
- [ ] confidence_score high (>0.7)
- [ ] learning_state = MASTERED (if mastery > 0.7)

### 3. Very Poor Score (0%)
Submit quiz with all wrong answers, slow time.

**Expected:**
- [ ] mastery_score near 0.0 (0.0-0.3)
- [ ] learning_state = WEAK
- [ ] Recommendations show beginner videos

### 4. Concept with Single Question
Quiz has only 1 question for a concept.

**Expected:**
- [ ] Still creates progress record
- [ ] confidence_score may be lower (less data)
- [ ] No errors

### 5. Missing Fields
Submit progress update with missing optional fields.

**Expected:**
- [ ] Uses defaults (e.g., 0.0 for previous_mastery)
- [ ] Still generates prediction
- [ ] No crashes

---

## Feature Importance Verification

### Check Feature Weights
After multiple quiz submissions:

```python
from app.ml.concept_mastery_predictor import get_predictor

predictor = get_predictor()
importance = predictor._get_feature_importance()

for feature, weight in sorted(importance.items(), key=lambda x: -x[1]):
    print(f"{feature}: {weight:.3f}")
```

**Expected top features:**
- [ ] `is_correct` has high importance (>0.15)
- [ ] `quiz_score` has high importance (>0.10)
- [ ] All features sum to 1.0

---

## Exploration Guarantee Test

### Get 100 Recommendations
```bash
for i in {1..10}; do
  curl "http://localhost:8000/api/adaptive/recommendations/adaptive?limit=10" \
    -H "Authorization: Bearer YOUR_JWT_TOKEN" >> recs_$i.json
done
```

**Count topics:**
```python
import json

topics = []
for i in range(1, 11):
    with open(f'recs_{i}.json') as f:
        data = json.load(f)
        topics.extend([r['topic'] for r in data['recommendations']])

from collections import Counter
print(Counter(topics))
```

**Expected:**
- [ ] At least 2-3 different topics appear
- [ ] ~10% of recommendations are from unseen topics
- [ ] Not all recommendations from user's primary interest

---

## Logging and Monitoring

### Check Recommendation Logs
```sql
SELECT 
  DATE_TRUNC('hour', created_at) as hour,
  COUNT(*) as rec_count,
  AVG(final_score) as avg_score,
  AVG(was_clicked::int) as click_rate
FROM adaptive_recommendations_log
WHERE user_id = 'YOUR_USER_ID'
GROUP BY hour
ORDER BY hour DESC;
```

**Expected:**
- [ ] Logs populated after each recommendation call
- [ ] `final_score` averages around 0.5-0.7
- [ ] Click rate data available (if frontend integrated)

### Check XGBoost Logs
```bash
grep "Concept mastery" backend/logs/app.log | tail -20
```

**Expected:**
- [ ] Prediction logs for each quiz submission
- [ ] No errors or warnings about model training
- [ ] Feature extraction success messages

---

## Final Validation Checklist

- [ ] All 4 database tables created
- [ ] All indexes created
- [ ] XGBoost model trained and saved
- [ ] Health endpoint returns "ready"
- [ ] Progress update endpoint works
- [ ] Progress summary endpoint works
- [ ] Adaptive recommendations endpoint works
- [ ] Mastery scores between 0.0-1.0
- [ ] Learning states correctly classified
- [ ] Learning velocity calculated
- [ ] Recommendations adapt to progress
- [ ] Exploration guarantee working (10% novel)
- [ ] Recommendation logging functional
- [ ] No errors in backend logs
- [ ] Performance <100ms per update

---

## Success Criteria

✅ **Functional:**
- User takes quiz → Progress updates → Mastery tracked → Recommendations adapt

✅ **Accurate:**
- Good performance (high score) → High mastery
- Poor performance → Low mastery
- Improving over time → Positive velocity

✅ **Adaptive:**
- Weak concepts → Beginner videos recommended
- Mastered concepts → Advanced videos recommended
- Unseen topics → Appear in 10% of recommendations

✅ **Performant:**
- <100ms average update time
- <50ms prediction time
- Handles 100+ concurrent users

✅ **Observable:**
- Logs populated
- Metrics tracked
- Errors caught and logged

---

## If Any Test Fails

1. Check backend logs: `tail -f backend/logs/app.log`
2. Check database schema: Re-run adaptive_learning_schema.sql
3. Verify dependencies: `pip list | grep xgboost`
4. Check model file: `ls backend/app/ml/models/`
5. Re-initialize predictor: `from app.ml.concept_mastery_predictor import initialize_predictor; initialize_predictor()`
6. Check Supabase connection: Test other endpoints
7. Consult: [ADAPTIVE_LEARNING_IMPLEMENTATION.md](ADAPTIVE_LEARNING_IMPLEMENTATION.md)

---

**Testing Complete!**  
If all checks pass, the adaptive learning system is production-ready.
