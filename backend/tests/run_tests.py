"""
EduTube Backend Comprehensive Test Runner
Tests all endpoints individually then runs integration flows
"""
import requests
import json
import time
from datetime import datetime

BASE_URL = "http://localhost:8000"

# Test results tracker
results = {
    "passed": [],
    "failed": [],
    "skipped": []
}

def log_result(test_id: str, passed: bool, message: str = ""):
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"{status} | {test_id}: {message}")
    if passed:
        results["passed"].append(test_id)
    else:
        results["failed"].append(test_id)

def test_health():
    """Phase 0: Health checks"""
    print("\n" + "="*60)
    print("PHASE 0: HEALTH CHECKS")
    print("="*60)
    
    # Test 1: Root endpoint
    try:
        r = requests.get(f"{BASE_URL}/")
        data = r.json()
        log_result("HEALTH-01", 
                   r.status_code == 200 and "EduTube API" in data.get("message", ""),
                   f"Root: {data.get('message', 'NO MESSAGE')}")
    except Exception as e:
        log_result("HEALTH-01", False, str(e))
    
    # Test 2: Health endpoint
    try:
        r = requests.get(f"{BASE_URL}/health")
        data = r.json()
        log_result("HEALTH-02", 
                   data.get("status") == "healthy",
                   f"Status: {data.get('status')}, Supabase: {data.get('supabase_url', '')[:30]}...")
    except Exception as e:
        log_result("HEALTH-02", False, str(e))

def test_auth():
    """Phase 1.1: Auth tests"""
    print("\n" + "="*60)
    print("PHASE 1.1: AUTHENTICATION")
    print("="*60)
    
    test_email = f"test_{int(time.time())}@example.com"
    test_password = "SecurePass123!"
    user_id = None
    access_token = None
    
    # AUTH-01: Signup
    try:
        r = requests.post(f"{BASE_URL}/auth/signup", json={
            "email": test_email,
            "password": test_password,
            "full_name": "Test User",
            "interests": ["Python", "Data Science"],
            "preferred_duration": "medium",
            "skill_level": "beginner"
        })
        data = r.json()
        user_id = data.get("user_id")
        log_result("AUTH-01", 
                   r.status_code == 200 and user_id is not None,
                   f"Signup: user_id={user_id[:8] if user_id else 'NONE'}...")
    except Exception as e:
        log_result("AUTH-01", False, str(e))
        return None, None, None  # Can't continue without signup
    
    # AUTH-02: Duplicate email
    try:
        r = requests.post(f"{BASE_URL}/auth/signup", json={
            "email": test_email,
            "password": test_password,
            "full_name": "Duplicate",
            "interests": [],
            "preferred_duration": "short"
        })
        log_result("AUTH-02", 
                   r.status_code == 400,
                   f"Duplicate email: {r.status_code}")
    except Exception as e:
        log_result("AUTH-02", False, str(e))
    
    # AUTH-03: Invalid email format
    try:
        r = requests.post(f"{BASE_URL}/auth/signup", json={
            "email": "not-an-email",
            "password": "test123",
            "full_name": "X",
            "interests": [],
            "preferred_duration": "short"
        })
        log_result("AUTH-03", 
                   r.status_code == 422,
                   f"Invalid email validation: {r.status_code}")
    except Exception as e:
        log_result("AUTH-03", False, str(e))
    
    # AUTH-04: Login
    try:
        r = requests.post(f"{BASE_URL}/auth/login", json={
            "email": test_email,
            "password": test_password
        })
        data = r.json()
        access_token = data.get("access_token")
        log_result("AUTH-04", 
                   r.status_code == 200 and access_token is not None,
                   f"Login: token={access_token[:20] if access_token else 'NONE'}...")
    except Exception as e:
        log_result("AUTH-04", False, str(e))
    
    # AUTH-05: Wrong password
    try:
        r = requests.post(f"{BASE_URL}/auth/login", json={
            "email": test_email,
            "password": "wrongpassword"
        })
        log_result("AUTH-05", 
                   r.status_code == 401,
                   f"Wrong password: {r.status_code}")
    except Exception as e:
        log_result("AUTH-05", False, str(e))
    
    # AUTH-07: Get user profile
    if access_token and user_id:
        try:
            r = requests.get(f"{BASE_URL}/auth/users/{user_id}",
                           headers={"Authorization": f"Bearer {access_token}"})
            data = r.json()
            log_result("AUTH-07", 
                       r.status_code == 200 and data.get("full_name") == "Test User",
                       f"Get profile: {data.get('full_name')}")
        except Exception as e:
            log_result("AUTH-07", False, str(e))
    
    return user_id, access_token, test_email

def test_videos(token: str, user_id: str):
    """Phase 1.2: Video tests"""
    print("\n" + "="*60)
    print("PHASE 1.2: VIDEOS")
    print("="*60)
    
    if not token:
        print("⚠️  Skipping video tests - no auth token")
        return None
    
    headers = {"Authorization": f"Bearer {token}"}
    video_id = None
    
    # VID-03: Without auth
    try:
        r = requests.get(f"{BASE_URL}/videos")
        log_result("VID-03", 
                   r.status_code == 401 or r.status_code == 403,
                   f"No auth: {r.status_code}")
    except Exception as e:
        log_result("VID-03", False, str(e))
    
    # VID-04: List videos
    try:
        r = requests.get(f"{BASE_URL}/videos", headers=headers)
        data = r.json()
        videos = data.get("videos", [])
        log_result("VID-04", 
                   r.status_code == 200,
                   f"List videos: {len(videos)} found")
        if videos:
            video_id = videos[0].get("id")
    except Exception as e:
        log_result("VID-04", False, str(e))
    
    # VID-01: Upload video (URL method)
    try:
        r = requests.post(f"{BASE_URL}/videos/upload", 
                         headers=headers,
                         data={
                             "title": "Test Video",
                             "description": "Test description",
                             "category": "Programming",
                             "difficulty": "beginner",
                             "tags": "python,test",
                             "duration": 300,
                             "video_url": "https://example.com/test.mp4",
                             "thumbnail_url": "https://example.com/thumb.jpg",
                             "creator": "Test Creator"
                         })
        data = r.json()
        if r.status_code == 200 and data.get("id"):
            video_id = data.get("id")
        log_result("VID-01", 
                   r.status_code == 200 and data.get("id") is not None,
                   f"Upload: video_id={data.get('id', 'NONE')[:8] if data.get('id') else 'NONE'}...")
    except Exception as e:
        log_result("VID-01", False, str(e))
    
    # VID-06: Get single video
    if video_id:
        try:
            r = requests.get(f"{BASE_URL}/videos/{video_id}", headers=headers)
            data = r.json()
            log_result("VID-06", 
                       r.status_code == 200 and data.get("title"),
                       f"Get video: {data.get('title', 'NO TITLE')}")
        except Exception as e:
            log_result("VID-06", False, str(e))
    
    # VID-07: Search
    try:
        r = requests.get(f"{BASE_URL}/videos/search?q=test", headers=headers)
        data = r.json()
        log_result("VID-07", 
                   r.status_code == 200,
                   f"Search: {len(data.get('videos', []))} results")
    except Exception as e:
        log_result("VID-07", False, str(e))
    
    return video_id

def test_interactions(token: str, user_id: str, video_id: str):
    """Phase 1.3: Interactions"""
    print("\n" + "="*60)
    print("PHASE 1.3: INTERACTIONS")
    print("="*60)
    
    if not token or not video_id:
        print("⚠️  Skipping interaction tests - missing token or video_id")
        return
    
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    
    # INT-01: Log watch
    try:
        r = requests.post(f"{BASE_URL}/interactions/watch",
                         headers=headers,
                         json={
                             "user_id": user_id,
                             "video_id": video_id,
                             "watch_duration": 120,
                             "completion_percentage": 0.4
                         })
        data = r.json()
        log_result("INT-01", 
                   r.status_code == 200,
                   f"Watch logged: {data.get('message', data)}")
    except Exception as e:
        log_result("INT-01", False, str(e))
    
    # INT-02: Update watch (same video, higher completion)
    try:
        r = requests.post(f"{BASE_URL}/interactions/watch",
                         headers=headers,
                         json={
                             "user_id": user_id,
                             "video_id": video_id,
                             "watch_duration": 280,
                             "completion_percentage": 0.95
                         })
        log_result("INT-02", 
                   r.status_code == 200,
                   "Watch updated")
    except Exception as e:
        log_result("INT-02", False, str(e))
    
    # INT-03: Like
    try:
        r = requests.post(f"{BASE_URL}/interactions/like",
                         headers=headers,
                         json={
                             "user_id": user_id,
                             "video_id": video_id,
                             "liked": True
                         })
        log_result("INT-03", 
                   r.status_code == 200,
                   "Video liked")
    except Exception as e:
        log_result("INT-03", False, str(e))

def test_recommendations(token: str, user_id: str):
    """Phase 1.5: Recommendations"""
    print("\n" + "="*60)
    print("PHASE 1.5: RECOMMENDATIONS")
    print("="*60)
    
    if not token or not user_id:
        print("⚠️  Skipping recommendation tests")
        return
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # REC-01: Get recommendations
    try:
        start = time.time()
        r = requests.get(f"{BASE_URL}/recommend/{user_id}", headers=headers)
        first_time = time.time() - start
        data = r.json()
        recs = data.get("recommended_videos", [])
        log_result("REC-01", 
                   r.status_code == 200,
                   f"Got {len(recs)} recommendations in {first_time:.2f}s")
    except Exception as e:
        log_result("REC-01", False, str(e))
    
    # REC-02: Cached (second call)
    try:
        start = time.time()
        r = requests.get(f"{BASE_URL}/recommend/{user_id}", headers=headers)
        second_time = time.time() - start
        log_result("REC-02", 
                   r.status_code == 200,
                   f"Cached call: {second_time:.2f}s (should be faster)")
    except Exception as e:
        log_result("REC-02", False, str(e))

def test_roadmap(token: str, user_id: str):
    """Phase 1.6: Roadmaps"""
    print("\n" + "="*60)
    print("PHASE 1.6: ROADMAPS")
    print("="*60)
    
    if not token:
        print("⚠️  Skipping roadmap tests")
        return
    
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    
    # ROAD-01: Get options
    try:
        r = requests.get(f"{BASE_URL}/roadmap/options")
        data = r.json()
        roadmaps = data.get("roadmaps", [])
        log_result("ROAD-01", 
                   r.status_code == 200 and len(roadmaps) >= 1,
                   f"Got {len(roadmaps)} roadmap options")
    except Exception as e:
        log_result("ROAD-01", False, str(e))
    
    # ROAD-02: Select roadmap
    try:
        r = requests.post(f"{BASE_URL}/roadmap/select",
                         headers=headers,
                         json={
                             "user_id": user_id,
                             "roadmap_id": "python-basics"
                         })
        data = r.json()
        log_result("ROAD-02", 
                   r.status_code == 200,
                   f"Selected roadmap: {data.get('roadmap_id', 'NONE')}")
    except Exception as e:
        log_result("ROAD-02", False, str(e))
    
    # ROAD-03: Get user roadmap
    try:
        r = requests.get(f"{BASE_URL}/roadmap/{user_id}", headers=headers)
        data = r.json()
        log_result("ROAD-03", 
                   r.status_code == 200 or r.status_code == 404,
                   f"User roadmap: progress={data.get('progress', 'N/A')}")
    except Exception as e:
        log_result("ROAD-03", False, str(e))

def test_progress(token: str, user_id: str):
    """Phase 1.7: Progress"""
    print("\n" + "="*60)
    print("PHASE 1.7: PROGRESS")
    print("="*60)
    
    if not token or not user_id:
        print("⚠️  Skipping progress tests")
        return
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        r = requests.get(f"{BASE_URL}/progress/{user_id}", headers=headers)
        data = r.json()
        log_result("PROG-01", 
                   r.status_code == 200,
                   f"Progress: {data.get('total_videos_watched', 0)} videos, {data.get('total_watch_time', 0)}s watched")
    except Exception as e:
        log_result("PROG-01", False, str(e))

def test_chatbot(token: str, user_id: str):
    """Phase 1.8: Chatbot"""
    print("\n" + "="*60)
    print("PHASE 1.8: CHATBOT")
    print("="*60)
    
    if not token or not user_id:
        print("⚠️  Skipping chatbot tests")
        return
    
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    
    # CHAT-01: Greeting
    try:
        r = requests.post(f"{BASE_URL}/chatbot/",
                         headers=headers,
                         json={"user_id": user_id, "message": "hello"})
        data = r.json()
        log_result("CHAT-01", 
                   r.status_code == 200 and data.get("action") == "greeting",
                   f"Greeting: {data.get('response', '')[:50]}...")
    except Exception as e:
        log_result("CHAT-01", False, str(e))
    
    # CHAT-02: Weak areas
    try:
        r = requests.post(f"{BASE_URL}/chatbot/",
                         headers=headers,
                         json={"user_id": user_id, "message": "what are my weak areas?"})
        data = r.json()
        log_result("CHAT-02", 
                   r.status_code == 200,
                   f"Weak areas response received")
    except Exception as e:
        log_result("CHAT-02", False, str(e))

def print_summary():
    """Print test summary"""
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    total = len(results["passed"]) + len(results["failed"])
    print(f"✅ Passed: {len(results['passed'])}/{total}")
    print(f"❌ Failed: {len(results['failed'])}/{total}")
    
    if results["failed"]:
        print("\nFailed tests:")
        for test in results["failed"]:
            print(f"  - {test}")

if __name__ == "__main__":
    print(f"\n🧪 EduTube Backend Test Runner")
    print(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🌐 Base URL: {BASE_URL}")
    
    # Run tests
    test_health()
    user_id, token, email = test_auth()
    video_id = test_videos(token, user_id)
    test_interactions(token, user_id, video_id)
    test_recommendations(token, user_id)
    test_roadmap(token, user_id)
    test_progress(token, user_id)
    test_chatbot(token, user_id)
    
    print_summary()
