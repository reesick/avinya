# 🎯 Recommendation Engine Integration Plan

## Current State Analysis

### ✅ What You Have:

**Recommendation Engine (Standalone)**
- Location: `/recommendation-engine/`
- ML Algorithms implemented:
  - `collaborative.py` - Collaborative filtering
  - `content_based.py` - Content-based filtering  
  - `knowledge_based.py` - Knowledge graph filtering
  - `hybrid.py` - Combines all three strategies
- Currently uses **dummy data**
- Has API endpoints ready: `/for-user/{user_id}`, `/similar/{video_id}`, `/learning-path/{user_id}`

**Backend (Main App)**
- Location: `/backend/`
- Has Supabase database with:
  - `videos` table (6 videos seeded)
  - `user_profiles` table (users with login)
  - Auth system working ✅
  - Video upload working ✅
- Empty files:
  - `app/services/recommendation_service.py` 
  - `app/routers/recommendations.py`

**Frontend**
- React/TypeScript app
- Mock recommendation service using fake data
- Components ready: `RecommendationCarousel`, `PersonalizedFeed`
- Hooks: `useRecommendations.ts`

---

## 🎯 Integration Strategy

### Phase 1: Connect Recommendation Engine to Supabase ⭐ (PRIORITY)

**Goal:** Replace dummy data with real data from your Supabase database

**Steps:**

1. **Implement Supabase Adapter** 
   - File: `recommendation-engine/app/database/supabase_adapter.py`
   - Connect to same Supabase instance as main backend
   - Fetch videos, users, watch history, interactions

2. **Update DataLoader**
   - Change default from `dummy` to `supabase`
   - Keep dummy as fallback for testing

3. **Add Required Database Tables**
   - `interactions` - Track video views, likes, completion
   - `watch_history` - Track what users watched
   - `user_skills` - Track user knowledge level per topic

**Files to Modify:**
- ✏️ `recommendation-engine/app/database/supabase_adapter.py` (create)
- ✏️ `recommendation-engine/app/config.py` (add Supabase credentials)
- ✏️ `recommendation-engine/.env` (add Supabase keys)

---

### Phase 2: Integrate ML Engine with Main Backend

**Goal:** Main backend calls recommendation engine for predictions

**Option A: Microservice Architecture** ⭐ (RECOMMENDED)
- Run recommendation engine as separate service (port 8001)
- Main backend (port 8000) makes HTTP calls to it
- Pros: Clean separation, ML models don't slow down main API
- Cons: Need to run two servers

**Option B: Merge Into One**
- Copy ML algorithms into main backend
- Pros: Single service
- Cons: Heavier dependencies, slower startup

**Recommended: Option A**

**Steps:**

1. **Update Main Backend Recommendation Service**
   - File: `backend/app/services/recommendation_service.py`
   - Make HTTP calls to ML engine at `http://localhost:8001`

2. **Add Recommendation Router**
   - File: `backend/app/routers/recommendations.py`
   - Endpoints: `/api/recommendations/for-me`, `/api/recommendations/similar/{video_id}`

3. **Register Router in Main App**
   - File: `backend/app/main.py`
   - Add recommendations router

**Files to Modify:**
- ✏️ `backend/app/services/recommendation_service.py` (implement HTTP client)
- ✏️ `backend/app/routers/recommendations.py` (create endpoints)
- ✏️ `backend/app/main.py` (register router)
- ✏️ `backend/app/models/recommendation.py` (define models)

---

### Phase 3: Update Frontend to Use Real Recommendations

**Goal:** Frontend calls main backend for personalized recommendations

**Steps:**

1. **Update Recommendation Service**
   - File: `src/services/recommendationService.ts`
   - Call `/api/recommendations/for-me` instead of mock data

2. **Update Components**
   - Pass real user ID from auth store
   - Display recommendation scores and reasons

3. **Add Recommendation Context**
   - Track what user watches
   - Send watch events to backend

**Files to Modify:**
- ✏️ `src/services/recommendationService.ts` (call real API)
- ✏️ `src/hooks/useRecommendations.ts` (pass user ID)
- ✏️ `src/components/recommendations/RecommendationCarousel.tsx` (use real data)

---

### Phase 4: Track User Interactions

**Goal:** Collect data to improve recommendations

**New Database Tables Needed:**

```sql
-- Track video interactions
CREATE TABLE interactions (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id UUID REFERENCES user_profiles(user_id),
  video_id UUID REFERENCES videos(id),
  interaction_type TEXT, -- 'view', 'like', 'complete', 'share'
  timestamp TIMESTAMPTZ DEFAULT NOW(),
  metadata JSONB -- completion_rate, watch_duration, etc.
);

-- Track watch history
CREATE TABLE watch_history (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id UUID REFERENCES user_profiles(user_id),
  video_id UUID REFERENCES videos(id),
  watch_duration INT, -- seconds
  completion_rate FLOAT, -- 0.0 to 1.0
  watched_at TIMESTAMPTZ DEFAULT NOW(),
  quiz_score FLOAT
);
```

**New Backend Endpoints:**
- `POST /api/interactions/track` - Record user interaction
- `POST /api/watch-history/record` - Record video watch
- `GET /api/watch-history/me` - Get user's watch history

---

### Phase 5: Real-Time Personalization

**Goal:** Recommendations update as user watches videos

**Steps:**

1. Track watch events in real-time
2. Invalidate recommendation cache
3. Re-fetch recommendations after interactions

---

## 📋 Implementation Checklist

### Week 1: Database Integration
- [ ] Create Supabase adapter in recommendation engine
- [ ] Add Supabase credentials to recommendation engine config
- [ ] Test data loading from Supabase
- [ ] Create `interactions` and `watch_history` tables

### Week 2: Backend Integration  
- [ ] Implement recommendation service in main backend
- [ ] Add recommendation router endpoints
- [ ] Test recommendation API calls
- [ ] Add interaction tracking endpoints

### Week 3: Frontend Integration
- [ ] Update frontend recommendation service
- [ ] Connect components to real API
- [ ] Add interaction tracking on video watch
- [ ] Test end-to-end flow

### Week 4: Optimization
- [ ] Add caching layer
- [ ] Optimize ML model performance
- [ ] Add recommendation explanations
- [ ] A/B test recommendation strategies

---

## 🚀 Quick Start Commands

### Start Both Services:

**Terminal 1 - Main Backend:**
```bash
cd backend
conda activate edutube
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - ML Engine:**
```bash
cd recommendation-engine
conda activate edutube
uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```

**Terminal 3 - Frontend:**
```bash
npm run dev
```

---

## 📊 Expected Data Flow

```
User watches video on Frontend
    ↓
Frontend sends event to Backend (port 8000)
    ↓
Backend saves to Supabase (interactions table)
    ↓
Frontend requests recommendations
    ↓
Backend calls ML Engine (port 8001)
    ↓
ML Engine queries Supabase for:
    - All videos
    - User profile & watch history
    - Other users' interactions
    ↓
ML Engine runs hybrid algorithm
    ↓
Returns ranked video IDs with scores
    ↓
Backend fetches full video details
    ↓
Returns to Frontend
    ↓
User sees personalized recommendations! 🎉
```

---

## 🎯 Next Steps

**I recommend starting with Phase 1 first:**

1. Create Supabase adapter to connect ML engine to real data
2. Test that recommendations work with real videos
3. Then integrate with main backend
4. Finally update frontend

**Would you like me to:**
1. ✅ Create the Supabase adapter for recommendation engine?
2. ✅ Implement the main backend recommendation service?
3. ✅ Update the frontend to use real recommendations?
4. ✅ Create the database tables for tracking interactions?

Let me know which phase you'd like to start with!
