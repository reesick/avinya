# Adaptive Learning System - Quick Setup Guide

## Overview
This guide walks you through setting up the adaptive learning system with concept-level progress tracking and XGBoost-powered recommendations.

## Prerequisites
- Backend already running on port 8000
- Supabase database configured
- Python 3.9+ with conda environment

---

## Step 1: Install Dependencies

```bash
cd backend
pip install xgboost==2.0.3 scikit-learn==1.8.0 numpy
```

Verify installation:
```bash
python -c "import xgboost; print(xgboost.__version__)"
# Should print: 2.0.3
```

---

## Step 2: Apply Database Schema

1. Go to Supabase Dashboard → SQL Editor
2. Create a new query
3. Copy contents of `backend/database/adaptive_learning_schema.sql`
4. Execute the query
5. Verify tables created:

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

Should return 4 rows.

---

## Step 3: Verify Backend Integration

The router is already included in `app/main.py`:

```python
from app.routers.adaptive_learning import router as adaptive_learning_router

app.include_router(adaptive_learning_router)  # /api/adaptive prefix
```

No changes needed if this is already present.

---

## Step 4: Start Backend

```bash
cd backend
uvicorn app.main:app --reload
```

Check logs for:
```
INFO: Concept mastery predictor initialized
```

---

## Step 5: Test Endpoints

### Health Check
```bash
curl http://localhost:8000/api/adaptive/health
```

Expected response:
```json
{
  "status": "healthy",
  "predictor": "ready"
}
```

### Interactive API Docs
Open browser: http://localhost:8000/docs

You should see new endpoints:
- POST /api/adaptive/progress/update
- GET /api/adaptive/progress/summary
- GET /api/adaptive/recommendations/adaptive

---

## Step 6: Test Progress Update

First, submit a quiz (use existing quiz endpoint), then:

```bash
curl -X POST http://localhost:8000/api/adaptive/progress/update \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{
    "quiz_id": "your-quiz-id",
    "video_id": "your-video-id",
    "topic": "Python",
    "question_answers": [
      {
        "question_id": "q1",
        "selected_answer": 0,
        "is_correct": true,
        "time_spent": 25.5,
        "explanation": "Correct!"
      }
    ],
    "quiz_data": {
      "questions": [
        {
          "id": "q1",
          "text": "What is Python?",
          "options": ["A", "B", "C", "D"],
          "correct_answer": 0,
          "concept_tags": ["basics", "introduction"]
        }
      ]
    },
    "quiz_result": {
      "score": 85,
      "difficulty": "intermediate",
      "attempt_number": 1
    }
  }'
```

Expected response:
```json
{
  "success": true,
  "updated_concepts": [
    {
      "topic": "Python",
      "concept": "basics",
      "mastery_score": 0.72,
      "learning_state": "LEARNING",
      "confidence_score": 0.85
    }
  ],
  "summary": "Updated mastery for 1 concepts"
}
```

---

## Step 7: Test Progress Summary

```bash
curl http://localhost:8000/api/adaptive/progress/summary \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

Expected response:
```json
{
  "user_id": "user-123",
  "weak_concepts": [],
  "learning_concepts": [
    {
      "concept": "basics",
      "mastery_score": 0.72,
      "total_attempts": 1
    }
  ],
  "mastered_concepts": [],
  "aggregate": {
    "total_concepts_tracked": 1,
    "average_mastery": 0.72,
    "average_learning_velocity": 0.0,
    "overall_accuracy": 0.85
  }
}
```

---

## Step 8: Test Adaptive Recommendations

```bash
curl http://localhost:8000/api/adaptive/recommendations/adaptive?limit=5 \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

Expected response:
```json
{
  "user_id": "user-123",
  "recommendations": [
    {
      "id": "video-1",
      "title": "Advanced Python Concepts",
      "interest_score": 0.65,
      "progress_need_score": 0.85,
      "collaborative_score": 0.45,
      "exploration_score": 0.30,
      "final_score": 0.64,
      "target_concepts": [
        {
          "concept": "classes",
          "mastery_score": 0.0,
          "learning_state": "WEAK"
        }
      ],
      "recommendation_reason": "Addresses your weak concept: classes"
    }
  ]
}
```

---

## Step 9: Verify XGBoost Model

Check if model file exists:
```bash
ls backend/app/ml/models/concept_mastery_model.pkl
```

If not found, the model will auto-train on synthetic data on first request.

To manually train:
```python
from app.ml.concept_mastery_predictor import initialize_predictor

initialize_predictor()  # Trains on 500 synthetic samples
```

---

## Troubleshooting

### Error: "Module not found: xgboost"
```bash
pip install xgboost==2.0.3
```

### Error: "Table user_concept_progress does not exist"
Re-run the SQL schema from Step 2.

### Error: "Model not trained"
Wait 1-2 seconds for auto-training on first request, or manually initialize.

### Low confidence scores
Normal for new concepts. Confidence improves with 3+ quiz attempts.

### Recommendations not adaptive
Ensure:
1. user_concept_progress table has records
2. POST /api/adaptive/progress/update returns success
3. User has taken at least 1 quiz

---

## Integration with Existing Quiz System

The adaptive system automatically integrates with your existing quiz flow:

1. User takes quiz → POST /api/quizzes/submit
2. After submission, call POST /api/adaptive/progress/update
3. System updates user_concept_progress
4. Recommendations auto-adjust on next fetch

**Optional: Auto-trigger from quiz submission**

In `app/routers/quizzes.py`, after quiz submission:

```python
from app.services.progress_tracking_service import get_progress_tracker

# ... existing quiz submission code ...

# Auto-update progress
tracker = get_progress_tracker(supabase)
await tracker.update_progress_from_quiz_submission(
    user_id=current_user['id'],
    quiz_id=quiz_id,
    video_id=video_id,
    question_answers=submission.user_answers,
    quiz_data=quiz_data,
    quiz_result=result_record,
    topic=quiz_data.get('topic', 'unknown')
)
```

---

## Next Steps

1. **Frontend Integration**:
   - Call `/api/adaptive/progress/summary` for analytics dashboard
   - Replace recommendation feed with `/api/adaptive/recommendations/adaptive`
   - Show progress breakdown (weak, learning, mastered)

2. **Populate Concept Mappings**:
   - Query existing quizzes to extract concept_tags
   - Populate `concept_topic_mapping` table
   - Map beginner/intermediate/advanced videos

3. **A/B Testing**:
   - Compare adaptive recommendations vs. old system
   - Track click-through rates in `adaptive_recommendations_log`

4. **Fine-tune Weights**:
   - Adjust scoring weights (currently 40/35/15/10)
   - Test different EMA alpha (currently 0.3)
   - Modify exploration percentage (currently 10%)

---

## Success Criteria

✅ All 4 tables created in Supabase  
✅ XGBoost model initializes without errors  
✅ Progress update endpoint returns success  
✅ Weak concepts show mastery < 0.4  
✅ Learning concepts show 0.4 ≤ mastery < 0.7  
✅ Mastered concepts show mastery ≥ 0.7  
✅ Recommendations rank weak concepts high (progress_need_score)  
✅ 10% of recommendations are exploratory  
✅ Learning velocity increases with improvements  

---

## Support

For detailed architecture and troubleshooting:
- See [ADAPTIVE_LEARNING_IMPLEMENTATION.md](ADAPTIVE_LEARNING_IMPLEMENTATION.md)
- Check [README.md](README.md) → Adaptive Learning System section

For issues, create a GitHub issue or check logs:
```bash
# Backend logs
tail -f backend/logs/app.log

# Check XGBoost predictor status
python -c "from app.ml.concept_mastery_predictor import get_predictor; print(get_predictor().is_trained)"
```
