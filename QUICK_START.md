# 🚀 Avinya System - Quick Start Guide

## ✅ System Status
All services are now running!

### 1️⃣ Backend API Server
- **URL**: http://localhost:8000
- **Status**: ✅ Running
- **Docs**: http://localhost:8000/docs (Swagger UI)
- **Terminal**: Started via `start_backend.ps1`

### 2️⃣ ML Recommendation Engine  
- **URL**: http://localhost:8001
- **Status**: ✅ Running
- **Docs**: http://localhost:8001/docs
- **Terminal**: Started via `start_ml_engine.ps1`

### 3️⃣ Frontend (React + Vite)
- **URL**: http://localhost:5174
- **Status**: ✅ Running
- **Terminal**: Started via `start_frontend.ps1`

---

## 🎯 Starting the System

### Method 1: Use PowerShell Scripts (Recommended)
```powershell
# Terminal 1 - Backend
powershell -ExecutionPolicy Bypass -File .\start_backend.ps1

# Terminal 2 - ML Engine  
powershell -ExecutionPolicy Bypass -File .\start_ml_engine.ps1

# Terminal 3 - Frontend
powershell -ExecutionPolicy Bypass -File .\start_frontend.ps1
```

### Method 2: Manual Start
```powershell
# Backend (Terminal 1)
cd E:\VScode\Avinya\backend
conda activate edutube
python -m uvicorn app.main:app --reload

# ML Engine (Terminal 2)
cd E:\VScode\Avinya\recommendation-engine  
conda activate edutube
python -m uvicorn app.main:app --reload --port 8001

# Frontend (Terminal 3)
cd E:\VScode\Avinya
npm run dev
```

---

## 🔑 Test Credentials
**Email**: test@avinya.com  
**Password**: Test123!@#

**User has skills**: Python, Machine Learning

---

## 🧪 Testing Quiz Generation

### 1. Generate Quiz for a Video
```bash
POST http://localhost:8000/api/quizzes/generate/{video_id}?num_questions=5
Authorization: Bearer YOUR_JWT_TOKEN
```

### 2. Get Quiz Questions
```bash
GET http://localhost:8000/api/quizzes/{quiz_id}
Authorization: Bearer YOUR_JWT_TOKEN
```

### 3. Submit Quiz Answers
```bash
POST http://localhost:8000/api/quizzes/submit
Authorization: Bearer YOUR_JWT_TOKEN
Content-Type: application/json

{
  "quiz_id": "xxx",
  "answers": [0, 2, 1, 3, 0],
  "time_taken": 180
}
```

### 4. Get Performance Analytics
```bash
GET http://localhost:8000/api/quizzes/analytics/performance
Authorization: Bearer YOUR_JWT_TOKEN
```
Returns:
- XGBoost predicted next score
- Histogram (base64 PNG) comparing you to all users
- Progress chart (base64 PNG) showing improvement trend

### 5. View Quiz History
```bash
GET http://localhost:8000/api/quizzes/history
Authorization: Bearer YOUR_JWT_TOKEN
```

---

## 📊 Quiz Features

### ✅ Implemented
- **DeepSeek AI Quiz Generation**: Generates 3-10 questions per video
- **Fallback Questions**: Default questions if API fails (Python, ML, React topics)
- **XGBoost Performance Prediction**: Predicts next quiz score
- **Visual Analytics**: 2 chart types (histogram + progress)
- **Progress Tracking**: Tracks topic, difficulty, attempt number, performance level
- **Detailed Feedback**: Explanations for each answer

### 📈 Progress Tracking Columns
- `topic` - Subject (Python, ML, React, etc.)
- `difficulty` - beginner/intermediate/advanced
- `attempt_number` - Counts retakes
- `performance_level` - excellent/good/average/needs_improvement

---

## 🔧 Environment Variables

### Backend `.env` (Required)
```env
DEEPSEEK_API_KEY=sk-your-api-key-here
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-key
JWT_SECRET_KEY=your-secret-key
```

### Get DeepSeek API Key
1. Visit: https://platform.deepseek.com
2. Sign up/login
3. Create API key
4. Add to `backend/.env`

---

## 📦 Dependencies Installed

### Python (edutube conda env)
- ✅ xgboost==2.0.3
- ✅ matplotlib==3.8.2
- ✅ seaborn==0.13.1
- ✅ pandas==3.0.0
- ✅ openai==1.6.1+
- ✅ scikit-learn==1.8.0

---

## 🗄️ Database Tables

### Quiz Tables (Supabase)
- ✅ `quizzes` - Stores generated quiz questions
- ✅ `quiz_results` - Stores user submissions with progress tracking

---

## 🎨 Frontend URLs

- **Home**: http://localhost:5174/
- **Login**: http://localhost:5174/login
- **Dashboard**: http://localhost:5174/dashboard
- **Watch Video**: http://localhost:5174/watch/{video_id}
- **Profile**: http://localhost:5174/profile
- **Roadmap**: http://localhost:5174/roadmap
- **Analytics**: http://localhost:5174/analytics

---

## 🔍 API Documentation

**Backend Swagger UI**: http://localhost:8000/docs  
**ML Engine Swagger UI**: http://localhost:8001/docs

---

## 🛠️ Troubleshooting

### Backend won't start
1. Check conda environment: `conda activate edutube`
2. Verify in correct directory: `E:\VScode\Avinya\backend`
3. Check dependencies: `pip list | findstr xgboost`

### Quiz generation fails
1. Check DeepSeek API key in `.env`
2. Fallback questions will be used if API unavailable
3. Check logs for errors

### Port already in use
- Backend (8000): Change in `start_backend.ps1` with `--port XXXX`
- ML Engine (8001): Default is 8001
- Frontend: Vite auto-selects next available port (5174)

---

## 📝 Next Steps

1. ✅ All services running
2. ⏭️ Login with test@avinya.com
3. ⏭️ Watch a Python/ML video to completion
4. ⏭️ Take the auto-generated quiz
5. ⏭️ View performance analytics
6. ⏭️ Check quiz history and progress

---

**System Ready! 🎉**
