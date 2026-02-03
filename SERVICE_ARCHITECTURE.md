# Service Architecture & Startup Guide

## Service Ports

Your application has **3 separate services** that must run simultaneously:

| Service | Port | Purpose |
|---------|------|---------|
| **Frontend** | 5173 | React/Vite UI |
| **Main Backend** | 8000 | Auth, Videos, Quizzes, User Management |
| **Recommendation Engine** | 8001 | ML-based personalized recommendations |

## Starting the Application

### Option 1: Start All Services (Recommended)

Open **3 separate PowerShell terminals** and run:

**Terminal 1 - Backend (Port 8000):**
```powershell
.\start_backend.ps1
```

**Terminal 2 - Recommendation Engine (Port 8001):**
```powershell
.\start_ml_engine.ps1
```

**Terminal 3 - Frontend (Port 5173):**
```powershell
.\start_frontend.ps1
```

### Option 2: Manual Start

If the scripts don't work, start each manually:

**Backend:**
```powershell
cd backend
conda activate edutube
uvicorn app.main:app --reload --port 8000
```

**Recommendation Engine:**
```powershell
cd recommendation-engine
conda activate edutube
uvicorn app.main:app --reload --port 8001
```

**Frontend:**
```powershell
npm run dev
```

## Verifying Services

Check if all services are running:

- **Frontend**: http://localhost:5173
- **Main Backend API**: http://localhost:8000/docs
- **Recommendation Engine**: http://localhost:8001/docs

Health checks:
- Backend: http://localhost:8000/health
- Recommendations: http://localhost:8001/health

## Current Issue - Port Conflict

❌ **Problem**: You started the recommendation-engine on port 8000, which conflicts with the main backend.

✅ **Solution**: 
1. Stop the current recommendation-engine (Ctrl+C)
2. Start it on port 8001: `uvicorn app.main:app --reload --port 8001`
3. Start the main backend on port 8000: `cd backend && uvicorn app.main:app --reload`

## API Routing

The frontend now correctly routes requests:

- **Auth, Videos, Quizzes** → `http://localhost:8000/api` (Main Backend)
- **Recommendations** → `http://localhost:8001/api` (Recommendation Engine)

## Troubleshooting

**"404 Not Found" on /api/auth/login:**
- You're hitting the wrong service (recommendation-engine instead of main backend)
- Make sure main backend is running on port 8000

**Port already in use:**
- Kill existing process: `Get-Process *uvicorn* | Stop-Process -Force`
- Or use different ports in the commands above

**CORS errors:**
- Both backends allow localhost:5173 by default
- Check CORS settings in backend configs if issues persist
