# 🎓 Personalized Learning Recommendation Engine

A hybrid recommendation system built with **FastAPI** that provides personalized video learning recommendations using multiple algorithmic strategies.

## 📋 Table of Contents

- [Overview](#overview)
- [System Architecture](#system-architecture)
- [Recommendation Algorithms](#recommendation-algorithms)
- [API Endpoints](#api-endpoints)
- [Installation & Setup](#installation--setup)
- [Usage Examples](#usage-examples)
- [Configuration](#configuration)
- [Project Structure](#project-structure)
- [Data Models](#data-models)
- [Future ML Enhancements](#future-ml-enhancements)

---

## 🎯 Overview

This recommendation engine provides personalized learning content recommendations by combining three complementary algorithmic approaches:

1. **Content-Based Filtering** (40% weight) - Matches videos to user interests and skill level
2. **Collaborative Filtering** (35% weight) - Recommends content popular among similar users
3. **Knowledge-Based Filtering** (25% weight) - Ensures proper learning progression and prerequisites

### Key Features

✅ **Multi-Strategy Hybrid Approach** - Combines 3 algorithms for robust recommendations  
✅ **Explainable AI** - Every recommendation includes reasoning and explanation  
✅ **Personalized Learning Paths** - Creates structured progression based on user knowledge  
✅ **Diversity & Quality** - Ensures category variety and balanced difficulty levels  
✅ **RESTful API** - Clean, well-documented endpoints  
✅ **Scalable Architecture** - Modular design with dependency injection  
✅ **Configurable** - Easy-to-tune algorithm weights and parameters  

---

## 🏗️ System Architecture

### Request Flow Pipeline

```
┌─────────────┐
│ HTTP Request│ GET /api/recommendations/for-user/{user_id}
└──────┬──────┘
       │
       ▼
┌─────────────────────────────────────────────────────┐
│              FastAPI Router Layer                   │
│  • Validates parameters                             │
│  • Dependency injection (DataLoader, Service)       │
└──────────────────────┬──────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────┐
│           Recommendation Service Layer              │
│  • Orchestrates data fetching                       │
│  • Calls hybrid recommendation engine               │
│  • Handles error fallbacks                          │
└──────────────────────┬──────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────┐
│              Data Loader Layer                      │
│  • Fetches user profile                             │
│  • Loads all videos (cached)                        │
│  • Retrieves watch history                          │
│  • Source: Dummy data (future: Supabase)            │
└──────────────────────┬──────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────┐
│           Hybrid Algorithm Engine                   │
│                                                     │
│  ┌───────────────┐  ┌──────────────┐  ┌─────────┐ │
│  │ Content-Based │  │Collaborative │  │Knowledge│ │
│  │   Algorithm   │  │   Algorithm  │  │ Based   │ │
│  │   (40% wt)    │  │   (35% wt)   │  │(25% wt) │ │
│  └───────┬───────┘  └──────┬───────┘  └────┬────┘ │
│          │                 │                │      │
│          └─────────────────┼────────────────┘      │
│                            ▼                       │
│                  ┌──────────────────┐              │
│                  │ Ensemble Scoring │              │
│                  │ (Weighted Avg)   │              │
│                  └────────┬─────────┘              │
│                           ▼                        │
│                  ┌──────────────────┐              │
│                  │ Diversification  │              │
│                  │ • Category mix   │              │
│                  │ • Difficulty bal │              │
│                  └────────┬─────────┘              │
│                           ▼                        │
│                  ┌──────────────────┐              │
│                  │   Top N Results  │              │
│                  └──────────────────┘              │
└──────────────────────┬──────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────┐
│              JSON Response                          │
│  {                                                  │
│    "user_id": "user_123",                          │
│    "recommendations": [...],                       │
│    "count": 10,                                    │
│    "strategies_used": ["content", "collaborative"] │
│  }                                                 │
└─────────────────────────────────────────────────────┘
```

---

## 🧠 Recommendation Algorithms

### 1. Content-Based Algorithm (40% weight)

**File**: `app/algorithms/content_based.py`

**Purpose**: Matches videos to user's interests, skill level, and preferences

**How It Works**:

```python
# Scoring Components:
1. Interest Score (40%)
   - Exact tag matches between user interests and video tags
   - Category alignment
   - Concept overlap

2. Difficulty Score (30%)
   - Matches user skill level (0-100)
   - Beginner: skill_level < 40
   - Intermediate: 40-70
   - Advanced: > 70

3. Category Score (20%)
   - Preference for user's preferred categories

4. Tag Density Score (10%)
   - Number of matching concepts

Final Score = (Interest × 0.4) + (Difficulty × 0.3) + (Category × 0.2) + (Tags × 0.1)
```

**Example**:
```
User Profile:
  - Interests: ["python", "machine-learning", "data-science"]
  - Skill Level: 55 (intermediate)
  
Video:
  - Tags: ["python", "pandas", "data-analysis"]
  - Difficulty: intermediate
  
Result:
  - Interest Score: 0.8 (1 exact match: python)
  - Difficulty Score: 1.0 (perfect match)
  - Final Score: 0.82
  - Reason: "Matches your interest in python at intermediate level"
```

---

### 2. Collaborative Filtering Algorithm - ML Enhanced (35% weight)

**File**: `app/algorithms/collaborative.py` + `app/algorithms/collaborative_ml_safe.py`

**Purpose**: Uses machine learning to discover hidden patterns in learner behavior and recommend videos that similar users enjoyed

**How It Works (Multi-Stage ML Pipeline)**:

```python
# Stage 1: Intelligent Learner Similarity Detection
   Using multi-dimensional similarity scoring:
   
   - Interest Similarity (50% weight)
     * Cosine similarity of interest vectors
     * Semantic matching of skill topics
     * Interest expansion (related topics)
   
   - Skill Level Similarity (30% weight)  
     * Euclidean distance of skill scores
     * Ideal learner skill difference: ±15 points
     * Normalized to 0-1 scale
   
   - Learning Style Matching (20% weight)
     * Match learning patterns (structured, exploratory, focused)
     * Completion rate similarity
     * Quiz score distribution matching
   
   Overall Similarity = (0.5 × interest) + (0.3 × skill) + (0.2 × style)
   → Keep users with similarity > 0.6 threshold

# Stage 2: ML-Based Pattern Recognition
   LightFM (Hybrid Matrix Factorization) when available:
   - Learn latent factors representing user preferences
   - Learn latent factors representing video characteristics
   - Model captures non-obvious patterns in viewing behavior
   - Predicts implicit user-video interactions
   
   If LightFM unavailable, fallback to:
   - Traditional CF with explicit rating aggregation
   - Popularity weighting based on similar user engagement

# Stage 3: Behavioral Aggregation
   For each video watched by similar learners:
   - Gather watch duration (implicit rating)
   - Collect quiz performance if available
   - Track completion rates
   - Weight all metrics by learner similarity score
   
   Aggregated Video Score = 
     Σ(similarity_score × watch_quality × engagement_metric)

# Stage 4: Intelligent Ranking with Context
   Final Collaborative Score = (ML_Prediction × 0.7) + (Popularity_Boost × 0.3)
   
   Where:
   - ML_Prediction = Output from LightFM or similarity-weighted aggregation
   - Popularity_Boost = Trend bonus for frequently recommended videos
   
   Additional factors:
   - Recency decay (recent watches weighted more heavily)
   - Category diversity (avoid recommending 5 ML videos)
   - Learner maturity (experienced users get advanced recommendations)

# Stage 5: Cold Start & Fallback Strategy
   If insufficient collaborative data (<3 similar users):
   - Bootstrap with content-based recommendations
   - Include trending videos in target skill category
   - Gradually build user profile for future CF
```

**ML Algorithm Details**:

**LightFM (When Available)**:
- **Algorithm**: Hybrid Matrix Factorization
- **Input**: User-video interaction matrix (implicit feedback)
- **Features**: 
  - User embeddings: Capture user preference patterns
  - Item embeddings: Capture video characteristics
  - Item metadata: Category, difficulty, tags as additional features
- **Output**: Predicted scores for unseen user-video pairs
- **Advantage**: Combines collaborative + content signals automatically

**Fallback (Traditional CF)**:
- **Algorithm**: User-User Collaborative Filtering
- **Similarity Metric**: Cosine similarity on high-dimensional user vectors
- **Vector Dimensions**: 
  - Interest vectors (one-hot encoded)
  - Skill profile
  - Learning patterns
  - Watch history engagement
- **Recommendation**: Weighted average of similar users' preferences

**Example with ML Enhancement**:
```
User A Profile:
  - Interests: ["python", "ml", "data-science"]
  - Skill Level: 55
  - Learning Style: Structured
  - Watch History: [python-basics, data-structures, pandas-intro]
  
LightFM Analysis:
  Discovered similar users: B, C, D
  └─ User B: similarity 0.87 (strong signal from LightFM)
  └─ User C: similarity 0.79 (moderate signal)
  └─ User D: similarity 0.72 (weak signal)

Similar Users' Behavior (Learned by ML):
  ✓ User B watched "Deep Learning 101" (9/10, 50 min watch)
  ✓ User C watched "Deep Learning 101" (8/10, 45 min watch)  
  ✓ User D watched "Deep Learning 101" (10/10, full video)
  
ML Pattern Recognition:
  - "Deep Learning 101" appears in all 3 similar users
  - Average engagement: (50+45+full)/3 = HIGH
  - LightFM hidden factor match: 0.89 (very similar to User A)

Final Collaborative Score:
  = 0.7 × LightFM_Prediction(0.89) + 0.3 × Popularity_Boost(1.0)
  = 0.7 × 0.89 + 0.3 × 1.0
  = 0.923 ⭐ (Very Strong ML Recommendation)
  
  Reason: "Very popular among 3 machine learning enthusiasts similar to you"
  Explanation: "Hidden patterns show ML practitioners with your profile enjoy this"
```

**Why ML is Better Than Simple CF**:
| Aspect | Simple CF | ML-Enhanced CF |
|--------|-----------|---|
| Pattern Recognition | Rule-based matching | Learns non-obvious patterns |
| Scalability | O(n²) user comparisons | Efficient factorization |
| Sparsity | Struggles with sparse data | Handles sparse matrices well |
| Cold Start | Requires explicit ratings | Works with implicit feedback |
| Accuracy | Good for dense populations | Superior across all scenarios |
| Context | Limited to explicit ratings | Learns from behavior signals |

---

### 3. Knowledge-Based Algorithm (25% weight)

**File**: `app/algorithms/knowledge_based.py`

**Purpose**: Ensures proper learning progression and prerequisite satisfaction

**How It Works**:

```python
# Knowledge Graph Structure:
python-basics → functions → classes → OOP
      ↓
data-structures → algorithms
      ↓
machine-learning → deep-learning

# Scoring Process:
1. Analyze Knowledge State
   - Extract completed concepts from watch history
   - Check completion rates and quiz scores
   - Build user's knowledge map

2. Identify Knowledge Gaps
   - Compare known concepts vs. available concepts
   - Find missing prerequisites for advanced topics

3. Calculate Learning Value
   - Gap Coverage (40%): How well video fills knowledge gaps
   - Prerequisites (30%): User has required background
   - Progression Value (20%): Appropriate next step in difficulty
   - Coherence (10%): Fits with recent learning

Final Score = (Gap × 0.4) + (Prerequisites × 0.3) + (Progression × 0.2) + (Coherence × 0.1)
```

**Example**:
```
User Knowledge State:
  - Completed: ["python-basics", "functions"]
  - Gap: ["classes", "data-structures"]
  
Video: "Object-Oriented Programming in Python"
  - Prerequisites: ["python-basics", "functions"] ✓
  - Covers Gap: ["classes", "OOP"]
  
Result:
  - Gap Coverage: 0.9
  - Prerequisites: 1.0
  - Score: 0.87
  - Reason: "Next logical step in your learning path - builds on functions"
```

---

### 4. Hybrid Ensemble

**File**: `app/algorithms/hybrid.py`

**How Ensemble Works**:

```python
# Step 1: Run all algorithms in parallel
content_recs = ContentBased.recommend(user, videos)      # 30 candidates
collab_recs = Collaborative.recommend(user, videos)      # 30 candidates
knowledge_recs = KnowledgeBased.recommend(user, videos)  # 30 candidates

# Step 2: Ensemble Scoring (for videos appearing in multiple results)
For each unique video:
  weighted_score = (
    content_score × 0.40 +
    collab_score × 0.35 +
    knowledge_score × 0.25
  )

# Step 3: Diversification
- Ensure minimum 3 different categories
- Balance difficulty distribution (30% beginner, 50% intermediate, 20% advanced)
- Avoid too many videos from same series/creator

# Step 4: Cold Start Handling
If user has < 3 watched videos:
  - Boost popular content
  - Add trending beginner-friendly videos

# Step 5: Return top N ranked by final score
```

---

## 🚀 API Endpoints

### Base URLs
- **Root**: `http://localhost:8000/`
- **API Prefix**: `http://localhost:8000/api/`

### Health & Status

#### `GET /`
Returns system information and status

**Response**:
```json
{
  "message": "Personalized Learning Recommendation Engine API",
  "version": "1.0.0",
  "status": "running",
  "mode": "dummy-data"
}
```

#### `GET /health`
Health check endpoint

**Response**:
```json
{
  "status": "healthy"
}
```

---

### Recommendations Endpoints

#### `GET /api/recommendations/for-user/{user_id}`

Get personalized video recommendations for a user

**Parameters**:
- `user_id` (path, required): User identifier
- `limit` (query, optional): Number of recommendations (1-50, default=10)
- `strategies` (query, optional): Comma-separated list of strategies to use
  - Options: `content`, `collaborative`, `knowledge`
  - Example: `content,collaborative`
  - Default: All strategies (hybrid)

**Example Request**:
```bash
GET /api/recommendations/for-user/user_1?limit=5&strategies=content,collaborative
```

**Response**:
```json
{
  "user_id": "user_1",
  "recommendations": [
    {
      "video": {
        "id": "video_42",
        "title": "Python Data Analysis with Pandas",
        "description": "Learn data analysis using pandas...",
        "category": "Data Science",
        "difficulty": "intermediate",
        "duration_minutes": 45,
        "tags": ["python", "pandas", "data-analysis"],
        "concepts": ["dataframes", "data-cleaning", "visualization"]
      },
      "score": 0.87,
      "reason": "Matches your interest in python at intermediate level",
      "strategy": "hybrid",
      "explanation": "Matches 2 of your interests at intermediate level"
    }
  ],
  "count": 5,
  "strategies_used": ["content", "collaborative"]
}
```

---

#### `GET /api/recommendations/similar/{video_id}`

Find videos similar to a given video (content-based similarity)

**Parameters**:
- `video_id` (path, required): Reference video ID
- `limit` (query, optional): Number of similar videos (1-20, default=10)

**Example Request**:
```bash
GET /api/recommendations/similar/video_5?limit=3
```

**Response**:
```json
[
  {
    "id": "video_12",
    "title": "Advanced Python Concepts",
    "category": "Programming",
    "difficulty": "intermediate",
    "tags": ["python", "decorators", "generators"]
  }
]
```

---

#### `GET /api/recommendations/learning-path/{user_id}`

Generate a structured learning path with progressive difficulty

**Parameters**:
- `user_id` (path, required): User identifier
- `target_skill` (query, optional): Target skill to learn

**Example Request**:
```bash
GET /api/recommendations/learning-path/user_1?target_skill=machine-learning
```

**Response**:
```json
[
  {
    "id": "video_1",
    "title": "Python Basics",
    "difficulty": "beginner"
  },
  {
    "id": "video_5",
    "title": "Data Structures",
    "difficulty": "intermediate"
  },
  {
    "id": "video_15",
    "title": "Machine Learning Fundamentals",
    "difficulty": "advanced"
  }
]
```

---

### Videos Endpoints

#### `GET /api/videos/`

List all videos with filtering and pagination

**Parameters**:
- `limit` (query, optional): Results per page (1-100, default=20)
- `offset` (query, optional): Pagination offset (default=0)
- `category` (query, optional): Filter by category
- `difficulty` (query, optional): Filter by difficulty (`beginner`, `intermediate`, `advanced`)

**Example Request**:
```bash
GET /api/videos/?limit=10&category=Data%20Science&difficulty=intermediate
```

**Response**:
```json
{
  "videos": [...],
  "total": 45,
  "limit": 10,
  "offset": 0
}
```

---

#### `GET /api/videos/{video_id}`

Get detailed information about a specific video

**Example Request**:
```bash
GET /api/videos/video_5
```

**Response**:
```json
{
  "id": "video_5",
  "title": "Python for Data Science",
  "description": "Comprehensive guide to using Python...",
  "category": "Data Science",
  "difficulty": "intermediate",
  "duration_minutes": 60,
  "instructor": "John Doe",
  "tags": ["python", "data-science", "numpy"],
  "concepts": ["arrays", "statistics", "visualization"],
  "prerequisites": ["python-basics"],
  "rating": 4.5,
  "views": 15000
}
```

---

### Users Endpoints

#### `GET /api/users/{user_id}`

Get user profile information

**Response**:
```json
{
  "id": "user_1",
  "email": "user@example.com",
  "name": "John Doe",
  "interests": ["python", "machine-learning", "data-science"],
  "learning_style": "visual",
  "skill_level": 55,
  "weekly_goal_hours": 10,
  "current_learning_path": ["python-basics", "data-structures"],
  "confidence_level": 65,
  "created_at": "2026-01-01T00:00:00"
}
```

---

#### `GET /api/users/{user_id}/history`

Get user's watch history

**Response**:
```json
{
  "user_id": "user_1",
  "history": [
    {
      "video_id": "video_5",
      "watched_at": "2026-01-15T10:30:00",
      "completion_rate": 0.95,
      "quiz_score": 85,
      "time_spent_minutes": 57
    }
  ],
  "count": 15
}
```

---

## 📦 Installation & Setup

### Prerequisites

- Python 3.8+
- pip package manager

### Installation Steps

1. **Clone the repository**:
```bash
git clone <repository-url>
cd recommendation-engine
```

2. **Create virtual environment** (recommended):
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Configure environment** (optional):
```bash
# Create .env file for custom settings
cp .env.example .env
```

5. **Run the application**:
```bash
# Using uvicorn directly
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Or using Python
python -m uvicorn app.main:app --reload
```

6. **Access the API**:
- API: http://localhost:8000
- Interactive Docs: http://localhost:8000/docs
- Alternative Docs: http://localhost:8000/redoc

---

## 💡 Usage Examples

### Example 1: Get Recommendations for a User

```python
import requests

response = requests.get(
    "http://localhost:8000/api/recommendations/for-user/user_1",
    params={
        "limit": 10,
        "strategies": "content,collaborative"
    }
)

recommendations = response.json()
print(f"Got {recommendations['count']} recommendations")

for rec in recommendations['recommendations']:
    print(f"📹 {rec['video']['title']}")
    print(f"   Score: {rec['score']:.2f}")
    print(f"   Reason: {rec['reason']}\n")
```

### Example 2: Find Similar Videos

```python
import requests

response = requests.get(
    "http://localhost:8000/api/recommendations/similar/video_5",
    params={"limit": 5}
)

similar_videos = response.json()
for video in similar_videos:
    print(f"- {video['title']} ({video['difficulty']})")
```

### Example 3: Get Learning Path

```python
import requests

response = requests.get(
    "http://localhost:8000/api/recommendations/learning-path/user_1"
)

path = response.json()
print("📚 Your Learning Path:")
for i, video in enumerate(path, 1):
    print(f"{i}. {video['title']} [{video['difficulty']}]")
```

### Example 4: Test Script

Run the included test script:

```bash
python test_recommendations.py
```

This script demonstrates:
- Fetching recommendations with different strategies
- Finding similar videos
- Generating learning paths
- Comparing algorithm outputs

---

## ⚙️ Configuration

### Configuration File: `app/config.py`

```python
class Settings(BaseSettings):
    # API Configuration
    app_name: str = "Personalized Learning Recommendation Engine"
    debug: bool = True
    
    # Data Source
    data_source: str = "dummy"  # "dummy" or "supabase"
    
    # Dummy Data Settings
    dummy_videos_count: int = 100
    dummy_users_count: int = 20
    
    # Algorithm Weights (MUST SUM TO 1.0)
    content_based_weight: float = 0.40
    collaborative_weight: float = 0.35
    knowledge_based_weight: float = 0.25
    
    # Recommendation Quality
    min_recommendation_score: float = 0.2
    max_recommendations_per_request: int = 50
    
    # Caching
    cache_ttl_seconds: int = 300  # 5 minutes
    
    # Diversity Settings
    min_category_diversity: int = 3
    difficulty_distribution: dict = {
        "beginner": 0.3,
        "intermediate": 0.5,
        "advanced": 0.2
    }
```

### Tuning Algorithm Weights

To adjust the importance of each algorithm, modify weights in `config.py`:

```python
# More emphasis on content-based
content_based_weight: float = 0.50
collaborative_weight: float = 0.30
knowledge_based_weight: float = 0.20

# More emphasis on collaborative
content_based_weight: float = 0.30
collaborative_weight: float = 0.50
knowledge_based_weight: float = 0.20
```

**Important**: Weights must always sum to 1.0!

---

## 📁 Project Structure

```
recommendation-engine/
│
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI application entry point
│   ├── config.py                  # Configuration settings
│   │
│   ├── algorithms/                # Recommendation algorithms
│   │   ├── __init__.py
│   │   ├── base.py               # Base algorithm class
│   │   ├── content_based.py      # Content-based filtering
│   │   ├── collaborative.py      # Collaborative filtering
│   │   ├── knowledge_based.py    # Knowledge-based filtering
│   │   └── hybrid.py             # Hybrid ensemble engine
│   │
│   ├── api/                       # API layer
│   │   ├── __init__.py
│   │   ├── schemas.py            # Pydantic schemas
│   │   └── endpoints/
│   │       ├── __init__.py
│   │       ├── recommendations.py # Recommendation endpoints
│   │       ├── videos.py         # Video endpoints
│   │       └── users.py          # User endpoints
│   │
│   ├── database/                  # Data access layer
│   │   ├── __init__.py
│   │   ├── data_loader.py        # Data loader abstraction
│   │   ├── dummy_data.py         # Dummy data generator
│   │   └── supabase_adapter.py   # Supabase adapter (future)
│   │
│   ├── models/                    # Data models
│   │   ├── __init__.py
│   │   ├── user.py               # User model
│   │   ├── video.py              # Video model
│   │   └── recommendation.py     # Recommendation model
│   │
│   ├── services/                  # Business logic layer
│   │   ├── __init__.py
│   │   ├── recommendation_service.py  # Main recommendation service
│   │   ├── user_analyzer.py      # User behavior analysis
│   │   └── embedding_service.py  # Embeddings (future ML)
│   │
│   └── utils/                     # Utilities
│       ├── __init__.py
│       ├── similarity.py         # Similarity calculations
│       ├── cache.py              # Caching utilities
│       └── simple_cache.py       # Simple cache implementation
│
├── tests/                         # Test suite
│   ├── __init__.py
│   ├── test_algorithms.py        # Algorithm unit tests
│   └── test_api.py               # API endpoint tests
│
├── docker-compose.yml             # Docker Compose configuration
├── Dockerfile                     # Docker image definition
├── requirements.txt               # Python dependencies
├── test_recommendations.py        # Manual testing script
└── README.md                      # This file
```

---

## 📊 Data Models

### User Model

```python
class User(BaseModel):
    id: str
    email: str
    name: str
    interests: List[str]              # ["python", "ml", "data-science"]
    learning_style: str               # "visual", "auditory", "kinesthetic"
    skill_level: int                  # 0-100 (0=beginner, 100=expert)
    weekly_goal_hours: int            # Target learning hours per week
    current_learning_path: List[str]  # Current concepts being learned
    confidence_level: int             # 0-100
    created_at: datetime
```

### Video Model

```python
class Video(BaseModel):
    id: str
    title: str
    description: str
    category: str                     # "Data Science", "Web Dev", etc.
    difficulty: DifficultyLevel       # beginner, intermediate, advanced
    duration_minutes: int
    instructor: str
    tags: List[str]                   # ["python", "pandas", "data-viz"]
    concepts: List[str]               # ["dataframes", "groupby", "pivot"]
    prerequisites: List[str]          # ["python-basics"]
    rating: float                     # 0.0-5.0
    views: int
    created_at: datetime
```

### Recommendation Model

```python
class Recommendation(BaseModel):
    video: Video                      # The recommended video
    score: float                      # 0.0-1.0 confidence score
    reason: str                       # "Matches your interest in python..."
    strategy: str                     # "hybrid", "content_based", etc.
    explanation: str                  # Detailed explanation
```

### Watch History

```python
{
    "video_id": str,
    "watched_at": datetime,
    "completion_rate": float,         # 0.0-1.0
    "quiz_score": int,                # 0-100
    "time_spent_minutes": int,
    "liked": bool
}
```

---

## 🔮 Future ML Enhancements

The current system uses **rule-based algorithms** with hand-tuned weights. Future ML improvements:

### 1. Matrix Factorization (Collaborative Filtering)
```python
from surprise import SVD

# Learn latent factors from user-video interactions
model = SVD(n_factors=50)
model.fit(ratings_data)

# Predict ratings using learned patterns
predicted_rating = model.predict(user_id, video_id)
```

### 2. Neural Collaborative Filtering
```python
# Deep learning model to learn complex user-video interactions
class NCFModel(tf.keras.Model):
    def __init__(self, num_users, num_videos):
        self.user_embedding = Embedding(num_users, 128)
        self.video_embedding = Embedding(num_videos, 128)
        self.dense_layers = [Dense(256), Dense(128), Dense(1)]
```

### 3. Content Embeddings (Semantic Similarity)
```python
from sentence_transformers import SentenceTransformer

# Learn semantic video representations
model = SentenceTransformer('all-MiniLM-L6-v2')
video_embedding = model.encode(video.title + video.description)
user_embedding = model.encode(user_interests)
similarity = cosine_similarity(user_embedding, video_embedding)
```

### 4. Two-Tower Neural Networks
```python
# Separate user and video towers for efficient retrieval
user_tower = Dense([256, 128, 64])  # User features → embedding
video_tower = Dense([256, 128, 64])  # Video features → embedding
similarity = dot_product(user_tower, video_tower)
```

### 5. Reinforcement Learning
```python
# Learn optimal recommendation policy
state = user_current_knowledge
action = recommend_video_id
reward = completion_rate + quiz_score
# Agent learns to maximize long-term engagement
```

**ML Requirements**:
- User interaction data (views, completions, ratings)
- Training pipeline
- Model serving infrastructure
- A/B testing framework

---

## 🔧 Development

### Running Tests

```bash
# Run all tests
pytest tests/

# Run specific test file
pytest tests/test_algorithms.py

# Run with coverage
pytest --cov=app tests/
```

### Running with Docker

```bash
# Build image
docker build -t recommendation-engine .

# Run container
docker run -p 8000:8000 recommendation-engine

# Using Docker Compose
docker-compose up
```

### Code Style

```bash
# Format code
black app/

# Lint code
flake8 app/

# Type checking
mypy app/
```

---

## 📝 API Documentation

Once the server is running, visit:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

These provide interactive API documentation with:
- All endpoints
- Request/response schemas
- Try-it-out functionality
- Example requests

---

## 🐛 Troubleshooting

### Issue: No recommendations returned

**Cause**: User has watched all videos in the filtered set  
**Solution**: Increase `limit` parameter or remove strategy filters

### Issue: All recommendations have same category

**Cause**: Low `min_category_diversity` setting  
**Solution**: Increase `min_category_diversity` in `config.py`

### Issue: Recommendations not personalized

**Cause**: Insufficient user history (<3 videos)  
**Solution**: System uses popular content for cold-start users (expected behavior)

---

## 📄 License

[Your License Here]

---

## 👥 Contributors

[Your Name/Team]

---

## 📞 Contact

For questions or issues, please contact: [your-email@example.com]

---

## 🎯 Summary

This recommendation engine uses a **hybrid approach** combining:
- **Content matching** for relevance
- **Collaborative filtering** for discovery
- **Knowledge graphs** for learning progression

All orchestrated through a clean **FastAPI** interface with full explainability.

**Current Status**: ✅ Fully functional with dummy data  
**Next Steps**: 🔄 Connect to Supabase, Add ML models, Implement A/B testing
