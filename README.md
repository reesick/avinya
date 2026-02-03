# Avinya - AI-Powered Personalized Learning Platform

A complete end-to-end learning platform with ML-driven recommendations, video tracking, and hybrid recommendation algorithms. Built with React, FastAPI, and Supabase.

## 🎯 Project Overview

Avinya is a personalized video learning platform that:
- Captures user interests through onboarding
- Tracks video completion and watch history
- Provides AI-powered personalized recommendations using hybrid algorithms
- Supports user engagement tracking for collaborative filtering
- Manages video uploads with metadata and categorization

---

## ✨ Implemented Features

### 1. **Authentication & User Management**
- ✅ Email/password signup with Supabase Auth
- ✅ JWT-based login with token refresh
- ✅ Secure password storage and validation
- ✅ User profile creation on signup
- ✅ Protected routes and middleware
- ✅ Current user info endpoint (/api/auth/me)

### 2. **Onboarding & Interest Collection**
- ✅ Multi-step onboarding form (5 steps)
- ✅ Interest selection (React, Python, ML, Web Dev, etc.)
- ✅ Goal setting
- ✅ Skill level selection (beginner/intermediate/advanced)
- ✅ Time availability preferences
- ✅ Interest sync to user_skills table via /api/interactions/skills

### 3. **Video Management**
- ✅ Video upload endpoint with file storage
- ✅ Video metadata (title, description, category, tags, topic)
- ✅ Video retrieval with filtering
- ✅ 21 seeded videos across multiple topics:
  - Python (4 videos)
  - Machine Learning (1 video)
  - React/JavaScript (5 videos)
  - Web Development (2 videos)
  - Backend, DevOps, APIs, Cloud, Testing, Git, TypeScript, Databases, CSS

### 4. **Watch Tracking & History**
- ✅ Real-time watch tracking (every 10 seconds)
- ✅ Tracks completion percentage (0-100%)
- ✅ Watch duration in seconds
- ✅ Stores to watch_history table
- ✅ Video end detection (100% completion)
- ✅ GET /api/interactions/watched - Retrieve user's watched videos with details

### 5. **Personalized Recommendations**
- ✅ **Content-Based Algorithm** (40% weight):
  - Matches user interests against video tags
  - Case-insensitive exact/partial tag matching
  - Category and topic matching
  - Tag enrichment with category/topic for better matching

- ✅ **Collaborative Filtering** (35% weight):
  - Analyzes viewing patterns of similar users
  - ML-enhanced mode with lightfm library
  - Finds users with similar interests and recommendations

- ✅ **Knowledge-Based Algorithm** (25% weight):
  - Builds user knowledge graph
  - Identifies learning gaps
  - Recommends next learning steps based on progression

- ✅ **Hybrid Recommendation Engine**:
  - Combines all 3 algorithms with weighted scoring
  - Runs in parallel for performance
  - Returns recommendations with strategy labels
  - Supports limit parameter (default: 10, max: 50)

### 6. **User Profile & Dashboard**
- ✅ Dashboard with personalized feed
- ✅ Profile page showing:
  - User name and email
  - Account status
  - Watched videos list with completion %
  - Completed video count

### 7. **Video Player**
- ✅ YouTube iframe player support
- ✅ Local video.js player support
- ✅ Auto-play and controls
- ✅ Auto-logging watch events every 10s
- ✅ Quiz trigger on video completion
- ✅ Responsive aspect ratio

### 8. **Data Integrity & Schema**
- ✅ Foreign key relationships between tables
- ✅ User profiles linked to auth users
- ✅ User skills linked to profiles
- ✅ Watch history linked to profiles
- ✅ Interactions linked to profiles
- ✅ Proper UUID handling for all IDs

### 9. **AI-Powered Quiz Generation**
- ✅ **DeepSeek API Integration** for quiz creation:
  - Automatic quiz generation when user completes video
  - 3-10 customizable questions per quiz
  - Difficulty levels (beginner/intermediate/advanced)
  - Smart fallback questions for API failures
  
- ✅ **Fallback Question Bank**:
  - Python (fundamental concepts)
  - Machine Learning (core algorithms)
  - React (component patterns)
  
- ✅ **Quiz Data Model**:
  - Question text, 4 multiple-choice options
  - Correct answer with explanation
  - Concept tags for learning tracking

### 10. **XGBoost Performance Tracking & Prediction**
- ✅ **Machine Learning Performance Analysis**:
  - XGBoost model trained on 200 synthetic quiz samples
  - Predicts next quiz score based on 5 features:
    - Current quiz score (60% weight)
    - Time per question
    - Number of attempts
    - Days since last quiz
    - Topic difficulty
  
- ✅ **Performance Prediction**:
  - Confidence intervals (±8% accuracy)
  - Performance categorization (Excellent/Good/Average/Needs Improvement)
  - Personalized study recommendations

- ✅ **Visual Analytics**:
  - **Histogram**: Compare your performance to all users
  - **Progress Chart**: Score trend over time with regression line
  - Base64 PNG charts embedded in API responses

### 11. **Quiz Submission & Scoring**
- ✅ Answer submission with time tracking
- ✅ Automatic score calculation
- ✅ Detailed feedback per question
- ✅ Progress tracking columns:
  - Topic (subject area)
  - Difficulty level
  - Attempt number (allows retakes)
  - Performance level (categorized)
- ✅ Quiz history with pagination

### 12. **Learning Progress Tracking**
- ✅ **Quiz Results Storage**:
  - Score, correct answers, time taken
  - User answers with explanation
  - Performance level categorization
  - Topic and difficulty metadata
  
- ✅ **Performance Analytics**:
  - User vs all users comparison
  - Historical trend analysis
  - Learning velocity calculation
  - Weak topic identification

### 13. **Adaptive Learning System** ⭐ NEW
- ✅ **Concept-Level Progress Tracking**:
  - Tracks mastery (0.0-1.0) for individual concepts
  - Exponential moving average smoothing (30% new, 70% previous)
  - Learning state classification (WEAK < 0.4, LEARNING 0.4-0.7, MASTERED > 0.7)
  - Learning velocity (rate of improvement per day)
  
- ✅ **XGBoost Concept Mastery Prediction**:
  - Predicts mastery score from 10 features:
    - Correctness of answer
    - Time spent on question
    - Quiz difficulty
    - Attempt number
    - Quiz score
    - Video completion %
    - Days since last attempt
    - Previous mastery score
    - Question difficulty factor
    - Time efficiency ratio
  - Confidence scoring for uncertainty quantification
  - Feature importance for interpretability
  
- ✅ **Adaptive Content Recommendation**:
  - Dynamic recommendations based on learning progress
  - Multi-factor scoring (40% progress need, 35% interest, 15% collaborative, 10% exploration)
  - Difficulty auto-adjustment:
    - WEAK concepts → Beginner videos
    - LEARNING concepts → Intermediate videos  
    - MASTERED concepts → Advanced + next-topic videos
  - 10% exploration guarantee prevents filter bubbles
  
- ✅ **Learning Analytics**:
  - Progress summary with weak/learning/mastered concepts
  - Aggregated metrics (average mastery, velocity, accuracy)
  - Time-to-mastery estimation
  - Personalized learning recommendations

---

## 🏗️ Architecture

### **Frontend (React + Vite)**
- Port: 5173/5174
- State management: Zustand (auth), React Query (data)
- Components: Modular, reusable UI components
- Pages: Login, Signup, Onboarding, Dashboard, Profile, Watch, Analytics

### **Backend API (FastAPI)**
- Port: 8000
- Framework: FastAPI with async support
- Database: Supabase PostgreSQL
- Authentication: JWT with Supabase Auth
- Endpoints:
  - `/api/auth/*` - Authentication
  - `/api/videos/*` - Video management
  - `/api/interactions/*` - Watch tracking & skills
  - `/api/recommendations/*` - Recommendation proxy to ML engine
  - `/api/quizzes/*` - Quiz generation, submission, analytics
  - `/api/adaptive/*` - Adaptive learning (progress, recommendations)

### **ML Recommendation Engine (FastAPI)**
- Port: 8001
- Framework: FastAPI with async support
- Algorithms: Content-based, Collaborative, Knowledge-based
- Data Source: Supabase via custom adapter
- Output: Hybrid recommendations with scores

### **ML Models**
- **XGBoost Performance Analyzer** (Port 8000):
  - Quiz score prediction from performance history
  - User vs peers comparison
  - Progress visualization
  
- **XGBoost Concept Mastery Predictor** (Port 8000):
  - Concept-level mastery prediction
  - Learning state classification
  - Velocity tracking
  - Confidence estimation

### **Database (Supabase/PostgreSQL)**
- **tables**:
  - `user_profiles` - User data with interests/goals
  - `videos` - Video metadata

  - `watch_history` - User viewing records
  - `user_skills` - User skills and proficiency
  - `interactions` - User interactions (view, like, etc.)
  - `quizzes` - Generated quiz questions with metadata
  - `quiz_results` - User quiz submissions with scores and tracking

---

## � Database Schema Documentation

### **1. user_profiles**
Stores user profile information and learning preferences.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK | Unique user identifier |
| email | VARCHAR(255) | UNIQUE, NOT NULL | User email address |
| full_name | VARCHAR(255) | | User's full name |
| created_at | TIMESTAMP | DEFAULT NOW() | Account creation time |
| updated_at | TIMESTAMP | DEFAULT NOW() | Last profile update |
| goals | TEXT | | JSON array of learning goals |
| skill_level | VARCHAR(50) | | beginner/intermediate/advanced |
| interests | TEXT | | JSON array of interests |
| time_available | VARCHAR(50) | | available time per week |
| profile_complete | BOOLEAN | DEFAULT FALSE | Onboarding completion status |
| avatar_url | TEXT | | Profile picture URL |

**Indexes:**
- `idx_user_profiles_email` on email
- `idx_user_profiles_created_at` on created_at

---

### **2. videos**
Stores metadata for all uploaded and seeded videos.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK | Unique video identifier |
| title | VARCHAR(255) | NOT NULL | Video title |
| description | TEXT | | Detailed description |
| youtube_id | VARCHAR(100) | | YouTube video ID (for iframe) |
| category | VARCHAR(100) | | Video category (Python, ML, React, etc.) |
| topic | VARCHAR(100) | | Specific topic area |
| tags | TEXT | | JSON array of tag strings |
| duration | INTEGER | | Video duration in seconds |
| thumbnail_url | TEXT | | Thumbnail image URL |
| uploaded_by | UUID | FK → user_profiles.id | Uploader user ID |
| upload_date | TIMESTAMP | DEFAULT NOW() | When video was uploaded |
| updated_at | TIMESTAMP | DEFAULT NOW() | Last metadata update |
| status | VARCHAR(50) | DEFAULT 'active' | active/archived/deleted |
| view_count | INTEGER | DEFAULT 0 | Total views |

**Indexes:**
- `idx_videos_category` on category
- `idx_videos_topic` on topic
- `idx_videos_tags` on tags (GIN index for JSON)
- `idx_videos_uploaded_by` on uploaded_by

---

### **3. watch_history**
Tracks user viewing activity for each video.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK | Unique record identifier |
| user_id | UUID | FK → user_profiles.id | User who watched |
| video_id | UUID | FK → videos.id | Video watched |
| watch_duration | INTEGER | | Seconds watched in this session |
| completion_percentage | DECIMAL(5,2) | | 0-100% of video watched |
| started_at | TIMESTAMP | DEFAULT NOW() | When viewing session started |
| ended_at | TIMESTAMP | | When viewing session ended |
| is_completed | BOOLEAN | DEFAULT FALSE | Did user watch 100%? |
| notes | TEXT | | User's personal notes |
| last_position | INTEGER | | Last watched position in seconds |
| watch_count | INTEGER | DEFAULT 1 | Number of times watched |

**Indexes:**
- `idx_watch_history_user_id` on user_id
- `idx_watch_history_video_id` on video_id
- `idx_watch_history_started_at` on started_at
- `idx_watch_history_is_completed` on is_completed

**Foreign Keys:**
- `FOREIGN KEY (user_id) REFERENCES user_profiles(id) ON DELETE CASCADE`
- `FOREIGN KEY (video_id) REFERENCES videos(id) ON DELETE CASCADE`

---

### **4. user_skills**
Maps user expertise levels to specific skills/topics.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK | Unique record identifier |
| user_id | UUID | FK → user_profiles.id | User profile |
| skill_name | VARCHAR(100) | | Skill/topic name (Python, React, ML) |
| proficiency_level | VARCHAR(50) | | beginner/intermediate/advanced/expert |
| experience_years | DECIMAL(3,1) | | Years of experience |
| created_at | TIMESTAMP | DEFAULT NOW() | When skill was added |
| updated_at | TIMESTAMP | DEFAULT NOW() | Last proficiency update |
| is_learning | BOOLEAN | DEFAULT TRUE | Currently learning this? |

**Indexes:**
- `idx_user_skills_user_id` on user_id
- `idx_user_skills_skill_name` on skill_name
- `idx_user_skills_user_skill` on (user_id, skill_name) UNIQUE

**Foreign Keys:**
- `FOREIGN KEY (user_id) REFERENCES user_profiles(id) ON DELETE CASCADE`

---

### **5. interactions**
Records user interactions beyond watch tracking.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK | Unique record identifier |
| user_id | UUID | FK → user_profiles.id | User who interacted |
| video_id | UUID | FK → videos.id | Video interacted with |
| interaction_type | VARCHAR(50) | | view/like/bookmark/share/comment |
| timestamp | TIMESTAMP | DEFAULT NOW() | When interaction occurred |
| metadata | JSONB | | Additional interaction data |

**Indexes:**
- `idx_interactions_user_id` on user_id
- `idx_interactions_video_id` on video_id
- `idx_interactions_interaction_type` on interaction_type
- `idx_interactions_timestamp` on timestamp

**Foreign Keys:**
- `FOREIGN KEY (user_id) REFERENCES user_profiles(id) ON DELETE CASCADE`
- `FOREIGN KEY (video_id) REFERENCES videos(id) ON DELETE CASCADE`

---

### **6. quizzes**
Stores auto-generated quiz metadata and questions.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK | Unique quiz identifier |
| video_id | UUID | FK → videos.id | Associated video |
| title | VARCHAR(255) | | Quiz title |
| description | TEXT | | Quiz description |
| total_questions | INTEGER | NOT NULL | Number of questions |
| difficulty | VARCHAR(50) | | beginner/intermediate/advanced |
| topic | VARCHAR(100) | | Subject topic |
| time_limit | INTEGER | | Time limit in seconds (optional) |
| passing_score | INTEGER | DEFAULT 70 | Minimum percentage to pass |
| questions | JSONB | NOT NULL | Array of question objects |
| created_at | TIMESTAMP | DEFAULT NOW() | When quiz was generated |
| updated_at | TIMESTAMP | DEFAULT NOW() | Last quiz update |
| is_active | BOOLEAN | DEFAULT TRUE | Quiz is available? |

**Question Structure (JSONB):**
```json
[
  {
    "id": "q1",
    "text": "What is Python?",
    "options": ["A) ...", "B) ...", "C) ...", "D) ..."],
    "correct_answer": 0,
    "explanation": "Python is...",
    "concept_tags": ["basics", "syntax"]
  }
]
```

**Indexes:**
- `idx_quizzes_video_id` on video_id
- `idx_quizzes_topic` on topic
- `idx_quizzes_difficulty` on difficulty
- `idx_quizzes_created_at` on created_at

**Foreign Keys:**
- `FOREIGN KEY (video_id) REFERENCES videos(id) ON DELETE CASCADE`

---

### **7. quiz_results**
Stores user quiz submissions and performance data.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK | Unique result identifier |
| user_id | UUID | FK → user_profiles.id | User who took quiz |
| quiz_id | UUID | FK → quizzes.id | Quiz taken |
| video_id | UUID | FK → videos.id | Associated video |
| score | INTEGER | | Score as percentage (0-100) |
| correct_answers | INTEGER | | Number of correct answers |
| total_questions | INTEGER | NOT NULL | Total questions answered |
| time_taken | INTEGER | | Time spent in seconds |
| is_passed | BOOLEAN | | Did user pass (score >= passing_score)? |
| submission_date | TIMESTAMP | DEFAULT NOW() | When quiz was submitted |
| topic | VARCHAR(100) | | Subject topic |
| difficulty | VARCHAR(50) | | beginner/intermediate/advanced |
| attempt_number | INTEGER | DEFAULT 1 | Which attempt is this? |
| performance_level | VARCHAR(50) | | excellent/good/average/needs_improvement |
| user_answers | JSONB | | User's answers with explanations |
| weak_topics | TEXT | | JSON array of weak areas |
| strengths | TEXT | | JSON array of strong areas |

**User Answers Structure (JSONB):**
```json
[
  {
    "question_id": "q1",
    "selected_answer": 0,
    "is_correct": true,
    "time_spent": 15,
    "explanation": "Correct! Because..."
  }
]
```

**Indexes:**
- `idx_quiz_results_user_id` on user_id
- `idx_quiz_results_quiz_id` on quiz_id
- `idx_quiz_results_submission_date` on submission_date
- `idx_quiz_results_topic` on topic
- `idx_quiz_results_performance_level` on performance_level
- `idx_quiz_results_user_attempt` on (user_id, quiz_id, attempt_number)

**Foreign Keys:**
- `FOREIGN KEY (user_id) REFERENCES user_profiles(id) ON DELETE CASCADE`
- `FOREIGN KEY (quiz_id) REFERENCES quizzes(id) ON DELETE CASCADE`
- `FOREIGN KEY (video_id) REFERENCES videos(id) ON DELETE CASCADE`

---

### **Database Relationships**

```
user_profiles (1) ──→ (N) watch_history ──→ (1) videos
    │
    ├──→ (N) user_skills
    ├──→ (N) interactions ──→ (1) videos
    └──→ (N) quiz_results ──→ (1) quizzes ──→ (1) videos
                         ↓
                    (tracks performance on)
```

---

### **Sample Queries**

#### Get user's watch history with video details
```sql
SELECT 
  v.title, 
  wh.completion_percentage, 
  wh.is_completed, 
  wh.started_at
FROM watch_history wh
JOIN videos v ON wh.video_id = v.id
WHERE wh.user_id = $1
ORDER BY wh.started_at DESC;
```

#### Get user's quiz performance
```sql
SELECT 
  q.title,
  qr.score,
  qr.is_passed,
  qr.submission_date,
  qr.attempt_number
FROM quiz_results qr
JOIN quizzes q ON qr.quiz_id = q.id
WHERE qr.user_id = $1
ORDER BY qr.submission_date DESC;
```

#### Find weak topics
```sql
SELECT 
  qr.topic,
  AVG(qr.score) as avg_score,
  COUNT(*) as attempts
FROM quiz_results qr
WHERE qr.user_id = $1
GROUP BY qr.topic
HAVING AVG(qr.score) < 70
ORDER BY avg_score ASC;
```

#### Get recommendations based on weak topics
```sql
SELECT DISTINCT v.*, qr.topic
FROM videos v
JOIN quiz_results qr ON v.topic = qr.topic
WHERE qr.user_id = $1 
  AND qr.score < 70
  AND v.id NOT IN (
    SELECT DISTINCT video_id FROM watch_history 
    WHERE user_id = $1 AND is_completed = TRUE
  )
ORDER BY v.created_at DESC;
```

---

## �📊 Data Flow

```
1. User Signup/Login
   ↓
2. Onboarding → Interests saved to user_skills
   ↓
3. Dashboard loads recommendations
   ↓
4. Backend queries ML engine at port 8001
   ↓
5. ML engine analyzes:
   - User interests (from user_skills)
   - User watch history
   - Video tags/categories
   - Similar user patterns
   ↓
6. Returns 3 algorithm scores + final recommendation
   ↓
7. Frontend displays personalized feed
   ↓
8. User watches video → 10s tracking → watch_history table
   ↓
9. Next recommendation request uses updated watch history
```

---

## 🚀 Getting Started

### **Prerequisites**
- Node.js 16+
- Python 3.9+
- Conda (for ML engine environment)
- Supabase account (PostgreSQL database)

### **Installation**

#### 1. **Clone & Setup Frontend**
```bash
cd avinya
npm install
npm run dev  # Port 5173/5174
```

#### 2. **Setup Backend API**
```bash
cd backend
conda activate edutube
pip install -r requirements.txt
uvicorn app.main:app --reload  # Port 8000
```

#### 3. **Setup ML Recommendation Engine**
```bash
cd recommendation-engine
conda activate edutube
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001  # Port 8001
```

#### 4. **Environment Variables**
Create `.env` in backend folder:
```env
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_key
SUPABASE_ANON_KEY=your_anon_key
SECRET_KEY=your_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
CORS_ORIGINS=http://localhost:5173,http://localhost:5174
DEBUG=True
ML_ENGINE_URL=http://localhost:8001
DEEPSEEK_API_KEY=your_deepseek_api_key  # For AI quiz generation
```

**Get DeepSeek API Key:**
1. Visit https://platform.deepseek.com
2. Sign up/login and add credits
3. Generate API key
4. Add to .env as `DEEPSEEK_API_KEY=sk-...`

---

## 🧪 Testing

### **Test User Credentials**
- **Email**: test@avinya.com
- **Password**: Test123456
- **Skills**: Python, Machine Learning (pre-configured)

### **Test Flow**
1. Login with test credentials
2. Go to Dashboard → See Python/ML video recommendations
3. Click a video → Watch it (tracking logs every 10 seconds)
4. Complete video (100%) or click "Take Quiz on This Video"
5. Answer 5 auto-generated quiz questions
6. Submit → See:
   - ✅ Your score and detailed answers
   - 🤖 XGBoost predicted next score
   - 📊 Performance distribution histogram
   - 📈 Learning progress chart with trend
   - 💡 Personalized recommendations
7. Go to Profile → See watched videos with completion %

---

## 📁 Project Structure

```
avinya/
├── src/
│   ├── components/
│   │   ├── common/          # Navbar, Sidebar, Layout
│   │   ├── video/           # VideoPlayer, VideoGrid
│   │   ├── quiz/            # QuizModal, QuizQuestion
│   │   └── recommendations/ # RecommendationCarousel
│   ├── pages/
│   │   ├── LoginPage.tsx
│   │   ├── SignupPage.tsx
│   │   ├── OnboardingPage.tsx
│   │   ├── DashboardPage.tsx
│   │   ├── ProfilePage.tsx
│   │   └── WatchPage.tsx
│   ├── services/
│   │   ├── api.ts           # Axios instance
│   │   ├── authService.ts
│   │   ├── videoService.ts
│   │   ├── interactionService.ts  # Watch tracking
│   │   └── recommendationService.ts
│   ├── hooks/
│   │   ├── useAuth.ts
│   │   ├── useVideoPlayer.ts
│   │   ├── useRecommendations.ts
│   │   └── useWatchedVideos.ts
│   ├── store/
│   │   ├── authStore.ts     # Zustand auth state
│   │   └── uiStore.ts
│   └── data/
│       └── mockVideos.ts    # Fallback data
│
├── backend/
│   ├── app/
│   │   ├── routers/
│   │   │   ├── auth.py
│   │   │   ├── videos.py
│   │   │   ├── interactions.py  # Watch tracking, skills
│   │   │   └── recommendations.py
│   │   ├── db/
│   │   │   ├── crud_users.py
│   │   │   ├── crud_videos.py
│   │   │   └── crud_interactions.py
│   │   ├── models/
│   │   │   ├── user.py
│   │   │   ├── video.py
│   │   │   └── interaction.py
│   │   └── core/
│   │       ├── config.py
│   │       ├── security.py   # JWT
│   │       └── database.py   # Supabase client
│   └── requirements.txt
│
└── recommendation-engine/
    ├── app/
    │   ├── algorithms/
    │   │   ├── content_based.py
    │   │   ├── collaborative.py
    │   │   ├── knowledge_based.py
    │   │   └── hybrid.py
    │   ├── database/
    │   │   ├── supabase_adapter.py
    │   │   └── data_loader.py
    │   ├── services/
    │   │   └── recommendation_service.py
    │   └── main.py
    └── requirements.txt
```

---

## 🔑 Key Implementation Details

### **Watch Tracking**
```typescript
// Every 10 seconds in VideoPlayer.tsx
logWatchMutation.mutate({
  video_id: videoId,
  watch_duration: elapsed_seconds,
  completion_percentage: 0-100,
})
```

### **Interest Matching**
```python
# ContentBasedAlgorithm._calculate_interest_score
- Exact tag matches (40%)
- Category matches (30%)
- Concept matches (20%)
- Partial tag matches (10%)
```

### **User Profile Link**
- Auth user_id (from Supabase Auth) → Profile ID (UUID in user_profiles)
- All interactions use profile ID for FK relationships

---

## 🐛 Known Issues & Fixes

### **Fixed**
- ✅ Pydantic validation errors (skill_level type mismatch)
- ✅ JSON string parsing for goals/interests fields
- ✅ CORS errors on port 5174
- ✅ Foreign key constraints for user_skills
- ✅ Video UUID instead of string IDs
- ✅ Event loop errors in ML engine

### **Improvements Made**
- ✅ Tag enrichment with category/topic
- ✅ Profile ID resolution in interactions router
- ✅ Proper error handling and logging
- ✅ Model validation with field validators

---

## 📈 Next Steps & Roadmap

### **Phase 2 - Quiz Integration** ✅ COMPLETE
- ✅ Quiz generation with DeepSeek AI
- ✅ Fallback questions for reliability
- ✅ Quiz scoring and feedback
- ✅ Quiz results tracking
- ✅ XGBoost performance prediction

### **Phase 2.5 - Adaptive Learning System** ✅ COMPLETE
- ✅ Concept-level progress tracking (user_concept_progress table)
- ✅ XGBoost concept mastery prediction (10 features)
- ✅ Exponential moving average smoothing
- ✅ Learning state classification (WEAK/LEARNING/MASTERED)
- ✅ Learning velocity tracking
- ✅ Adaptive content recommendation (40% progress need, 35% interest, 15% collab, 10% explore)
- ✅ 10% exploration guarantee
- ✅ Difficulty auto-adjustment based on mastery
- ✅ Progress analytics endpoints

### **Phase 3 - Advanced Analytics**
- [x] Concept-level mastery tracking ✅
- [x] Learning velocity calculation ✅
- [ ] Enhanced performance dashboards (frontend visualization)
- [ ] Learning streaks and milestones
- [ ] Comparative analytics (user vs peers - backend ready)
- [ ] Topic mastery levels (backend ready)
- [ ] Completion certificates

### **Phase 4 - Community Features**
- [ ] User comments on videos
- [ ] Discussion forums
- [ ] Peer learning groups
- [ ] Instructor dashboard
- [ ] Leaderboards

### **Phase 5 - Advanced ML**
- [x] Adaptive difficulty (auto-adjust video difficulty) ✅
- [x] Personalized learning paths (adaptive recommendations) ✅
- [ ] Skill gap analysis (prerequisite detection)
- [ ] Curriculum sequencing (concept DAG)
- [ ] Spaced repetition scheduling
- [ ] Time-to-mastery estimation (partially implemented)

---

## 🛠️ Technologies Used

| Layer | Technology | Version |
|-------|-----------|---------|
| Frontend | React | 18 |
| Frontend | TypeScript | 5 |
| Frontend | Vite | 5.4 |
| Frontend | Tailwind CSS | 3 |
| Backend | FastAPI | 0.104 |
| Backend | Pydantic | 2.4 |
| Backend | Python | 3.9+ |
| Database | Supabase | Latest |
| Database | PostgreSQL | 14+ |
| ML | XGBoost | 2.0.3 |
| ML | NumPy | 2.1 |
| ML | LightFM | Latest |
| ML | Scikit-learn | 1.6 |

---

## 📝 API Endpoints

### **Authentication**
- `POST /api/auth/signup` - Register user
- `POST /api/auth/login` - Login user
- `GET /api/auth/me` - Get current user profile

### **Videos**
- `GET /api/videos` - List all videos
- `GET /api/videos/{video_id}` - Get video details
- `POST /api/videos/upload` - Upload new video

### **Interactions**
- `POST /api/interactions/record` - Log view interaction
- `POST /api/interactions/watch` - Log watch history
- `POST /api/interactions/skills` - Update user skills
- `GET /api/interactions/watched` - Get user's watched videos

### **Recommendations**
- `GET /api/recommendations/for-user/{user_id}?limit=10` - Get personalized recommendations
- `GET /api/recommendations/similar/{video_id}` - Get similar videos

### **Quizzes**
- `POST /api/quizzes/generate/{video_id}?num_questions=5` - Generate quiz from video using DeepSeek AI
- `GET /api/quizzes/{quiz_id}` - Retrieve quiz questions (without answers)
- `POST /api/quizzes/submit` - Submit answers and get score
- `GET /api/quizzes/analytics/performance` - Get XGBoost performance prediction + charts
- `GET /api/quizzes/history` - Get user's quiz history with pagination

### **Adaptive Learning** ⭐ NEW
- `POST /api/adaptive/progress/update` - Update concept mastery from quiz submission (XGBoost)
- `GET /api/adaptive/progress/summary` - Get learning progress summary (weak, learning, mastered concepts)
- `GET /api/adaptive/recommendations/adaptive?limit=10` - Get adaptive recommendations based on progress

---

## 🎓 Adaptive Learning System

### Overview
The Adaptive Learning System uses **XGBoost-powered concept mastery prediction** to personalize learning paths. Each quiz submission triggers automatic progress updates and recommendation adjustments.

### Key Features

**1. Concept-Level Progress Tracking**
- Tracks mastery (0.0-1.0) for individual concepts
- Exponential moving average smoothing (70% previous, 30% new prediction)
- Learning state classification:
  - 🔴 WEAK (< 0.4) - Needs intervention
  - 🟡 LEARNING (0.4-0.7) - In progress
  - 🟢 MASTERED (> 0.7) - Competent

**2. XGBoost Concept Mastery Predictor**
- Predicts mastery from 10 features:
  - Answer correctness, time spent, quiz difficulty
  - Attempt number, quiz score, video completion %
  - Days since last attempt, previous mastery
  - Question difficulty, time efficiency
- Confidence scoring for uncertainty estimation
- Feature importance for interpretability

**3. Adaptive Recommendations**
- Multi-factor scoring:
  - **40%** Progress need score (weak concepts)
  - **35%** Interest score (user preferences)
  - **15%** Collaborative score (similar users)
  - **10%** Exploration score (discovery)
- Difficulty auto-adjustment:
  - WEAK → Beginner videos
  - LEARNING → Intermediate videos
  - MASTERED → Advanced + next topics
- 10% exploration guarantee prevents filter bubbles

**4. Learning Analytics**
- Progress dashboard with weak/learning/mastered breakdown
- Aggregate metrics (average mastery, velocity, accuracy)
- Time-to-mastery estimation
- Personalized recommendations

### API Examples

**Update Progress After Quiz:**
```bash
POST /api/adaptive/progress/update
{
  "quiz_id": "abc-123",
  "video_id": "def-456",
  "topic": "Python",
  "question_answers": [
    {"question_id": "q1", "is_correct": true, "time_spent": 25.5}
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
      "learning_velocity": 0.015
    }
  ]
}
```

**Get Progress Summary:**
```bash
GET /api/adaptive/progress/summary

Response:
{
  "weak_concepts": [
    {
      "concept": "Recursion",
      "mastery_score": 0.35,
      "total_attempts": 3,
      "time_to_mastery_days": 14
    }
  ],
  "aggregate": {
    "average_mastery": 0.56,
    "average_learning_velocity": 0.015,
    "overall_accuracy": 0.72
  },
  "recommendations": [
    "⚠️ Focus on Recursion, Pointers (2 weak concepts)",
    "✅ Great job mastering 4 concepts!"
  ]
}
```

**Get Adaptive Recommendations:**
```bash
GET /api/adaptive/recommendations/adaptive?limit=10

Response:
{
  "recommendations": [
    {
      "title": "Understanding Recursion",
      "interest_score": 0.65,
      "progress_need_score": 0.85,  // Addresses weak concept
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
```

### Implementation Details

**Database Schema:**
```sql
-- Concept progress tracking
user_concept_progress (
  user_id, topic, concept,
  mastery_score (0.0-1.0),
  confidence_score (0.0-1.0),
  learning_state (WEAK/LEARNING/MASTERED),
  learning_velocity,
  total_attempts, correct_attempts
)

-- Concept mapping (pre-computed)
concept_topic_mapping (
  concept, topic,
  video_ids[], beginner_video_ids[], intermediate_video_ids[], advanced_video_ids[],
  prerequisite_concepts[], next_concepts[]
)

-- Recommendation log for A/B testing
adaptive_recommendations_log (
  user_id, video_id,
  interest_score, progress_need_score, collaborative_score, exploration_score,
  final_score, rank_position,
  was_clicked, was_completed
)
```

**ML Model Details:**
- Algorithm: XGBRegressor
- Trees: 100
- Max Depth: 5
- Learning Rate: 0.1
- Training Data: 500 synthetic samples with realistic patterns
- Feature Normalization: Z-score (mean=0, std=1)
- Output: Mastery score (0.0-1.0) + Confidence score

### Complete Setup

**1. Apply Database Schema:**
```bash
# In Supabase SQL Editor:
-- Copy contents of backend/database/adaptive_learning_schema.sql
-- Execute all tables and indexes
```

**2. Install Dependencies:**
```bash
cd backend
pip install xgboost==2.0.3 scikit-learn numpy
```

**3. Restart Backend:**
```bash
uvicorn app.main:app --reload  # Port 8000
```

**4. Test Endpoints:**
```bash
curl http://localhost:8000/api/adaptive/health
curl http://localhost:8000/docs  # Interactive API docs
```

### Testing Checklist

- [ ] Quiz submission triggers progress update
- [ ] XGBoost model initializes without errors
- [ ] Progress summary shows updated concepts
- [ ] Weak concepts appear with mastery < 0.4
- [ ] Adaptive recommendations rank weak concepts high
- [ ] Learning velocity increases with improvements
- [ ] Exploration score includes unseen topics
- [ ] Confidence score reflects data quantity

See [ADAPTIVE_LEARNING_IMPLEMENTATION.md](ADAPTIVE_LEARNING_IMPLEMENTATION.md) for detailed architecture and troubleshooting.

---

## 📞 Support & Contact

For issues or questions, please create an issue in the repository.

---

**Last Updated**: February 3, 2026
**Status**: Core Features ✅ | Adaptive Learning ✅ | Phase 3 🚧

Create a production build:

```bash
npm run build
```

Preview the production build:

```bash
npm run preview
```

## Project Structure

```
src/
├── components/     # Reusable UI components
├── pages/          # Page components
├── contexts/       # React Context providers
├── data/           # Mock data files
├── api/            # Mock API functions
├── types/          # TypeScript type definitions
└── App.tsx         # Main app component
```

## Features Overview
````

### Onboarding
Multi-step form to capture user interests, goals, experience level, and time availability.

### Dashboard
Personalized dashboard with:
- Continue learning card
- Quick stats (streak, accuracy, hours)
- Recommended videos

### Video Learning
- YouTube video player
- Self-assessment options
- Lesson notes
- Quiz access

### Quizzes
- Multiple choice questions
- Immediate feedback
- Score summary
- Weak concepts identification

### Roadmap
Visual journey map showing:
- Learning milestones
- Progress tracking
- Topic organization

### Analytics
Charts and insights for:
- Time spent per topic
- Quiz score trends
- Learning streaks

## Mock Data

All data is mocked - no backend required. Mock data includes:
- 8 sample videos
- 4 quizzes
- 5 roadmap steps
- Sample analytics

## License

MIT
