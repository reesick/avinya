"""
EduTube Backend - Complete API Test Script
Tests all 17 endpoints with proper authentication
Run: python tests/test_all_apis.py
"""
import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8000"
TEST_EMAIL = f"test_{datetime.now().strftime('%H%M%S')}@example.com"
TEST_PASSWORD = "SecurePass123!"

# Colors for terminal
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
RESET = "\033[0m"
BOLD = "\033[1m"

def log_pass(name, details=""):
    print(f"{GREEN}✅ PASS{RESET} | {name}: {details}")

def log_fail(name, details=""):
    print(f"{RED}❌ FAIL{RESET} | {name}: {details}")

def log_info(msg):
    print(f"{YELLOW}ℹ️  {msg}{RESET}")

def safe_json(response):
    """Safely parse JSON from response"""
    try:
        return response.json()
    except:
        return {"error": response.text[:100]}


print(f"""
{BOLD}{'='*60}
🧪 EduTube Backend - Complete API Test
📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
🌐 {BASE_URL}
{'='*60}{RESET}
""")

results = {"passed": 0, "failed": 0, "tests": []}

def test(name, passed, details=""):
    if passed:
        log_pass(name, details)
        results["passed"] += 1
        results["tests"].append({"name": name, "passed": True})
    else:
        log_fail(name, details)
        results["failed"] += 1
        results["tests"].append({"name": name, "passed": False, "error": details})

# ==================== PHASE 1: HEALTH ====================
print(f"\n{BOLD}PHASE 1: HEALTH CHECKS{RESET}")

# Test 1: Root endpoint
r = requests.get(f"{BASE_URL}/")
test("1. Root endpoint", r.status_code == 200, r.json().get("message", r.text[:50]))

# Test 2: Health endpoint
r = requests.get(f"{BASE_URL}/health")
test("2. Health endpoint", r.status_code == 200, r.json().get("status", r.text[:50]))

# ==================== PHASE 2: AUTH ====================
print(f"\n{BOLD}PHASE 2: AUTHENTICATION{RESET}")

# Test 3: Signup
r = requests.post(f"{BASE_URL}/auth/signup", json={
    "email": TEST_EMAIL,
    "password": TEST_PASSWORD,
    "full_name": "Test User",
    "interests": ["Python", "Data Science"],
    "preferred_duration": "medium",
    "skill_level": "beginner"
})
test("3. Signup", r.status_code == 200, f"user_id={r.json().get('user_id', 'N/A')[:12]}...")

# Test 4: Duplicate signup should fail
r = requests.post(f"{BASE_URL}/auth/signup", json={
    "email": TEST_EMAIL,
    "password": TEST_PASSWORD,
    "full_name": "Test User",
    "interests": ["Python"],
    "preferred_duration": "medium",
    "skill_level": "beginner"
})
test("4. Duplicate signup blocked", r.status_code == 400, r.json().get("detail", "")[:40])

# Test 5: Login
r = requests.post(f"{BASE_URL}/auth/login", json={
    "email": TEST_EMAIL,
    "password": TEST_PASSWORD
})
login_data = r.json()
TOKEN = login_data.get("access_token", "")
USER_ID = login_data.get("user_id", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}"}
test("5. Login", r.status_code == 200 and TOKEN, f"token_length={len(TOKEN)}")

# Test 6: Wrong password
r = requests.post(f"{BASE_URL}/auth/login", json={
    "email": TEST_EMAIL,
    "password": "WrongPassword123!"
})
test("6. Wrong password rejected", r.status_code == 401, r.json().get("detail", "")[:30])

# Test 7: Get user profile
r = requests.get(f"{BASE_URL}/auth/users/{USER_ID}", headers=HEADERS)
test("7. Get user profile", r.status_code == 200, f"name={r.json().get('full_name', 'N/A')}")

# ==================== PHASE 3: VIDEOS ====================
print(f"\n{BOLD}PHASE 3: VIDEOS{RESET}")

# Test 8: List videos (public)
r = requests.get(f"{BASE_URL}/videos/")
test("8. List videos (public)", r.status_code == 200, f"count={len(r.json().get('videos', []))}")

# Test 9: Upload video
r = requests.post(f"{BASE_URL}/videos/upload", headers=HEADERS, data={
    "title": f"Test Video {datetime.now().strftime('%H%M%S')}",
    "category": "Programming",
    "difficulty": "beginner",
    "duration": 300,
    "video_url": "https://example.com/test.mp4",
    "description": "A test video"
})
VIDEO_ID = r.json().get("video_id", "") if r.status_code == 200 else ""
test("9. Upload video", r.status_code == 200, f"video_id={VIDEO_ID[:12]}..." if VIDEO_ID else r.text[:50])

# Test 10: Get video details
if VIDEO_ID:
    r = requests.get(f"{BASE_URL}/videos/{VIDEO_ID}")
    test("10. Get video details", r.status_code == 200, f"title={r.json().get('title', 'N/A')[:20]}")
else:
    test("10. Get video details", False, "No video_id from upload")

# Test 11: Search videos
r = requests.get(f"{BASE_URL}/videos/search?q=test")
test("11. Search videos", r.status_code == 200, f"results={len(r.json())}")

# ==================== PHASE 4: INTERACTIONS ====================
print(f"\n{BOLD}PHASE 4: INTERACTIONS{RESET}")

# Test 12: Log watch event
if VIDEO_ID:
    r = requests.post(f"{BASE_URL}/interactions/watch", headers=HEADERS, json={
        "video_id": VIDEO_ID,
        "watch_time": 120,
        "completed": False
    })
    test("12. Log watch event", r.status_code == 200, f"logged={r.json().get('logged', False)}")
else:
    test("12. Log watch event", False, "No video_id")

# Test 13: Like video
if VIDEO_ID:
    r = requests.post(f"{BASE_URL}/interactions/like/{VIDEO_ID}", headers=HEADERS)
    test("13. Like video", r.status_code == 200, f"liked={r.json().get('liked', False)}")
else:
    test("13. Like video", False, "No video_id")

# ==================== PHASE 5: RECOMMENDATIONS ====================
print(f"\n{BOLD}PHASE 5: RECOMMENDATIONS{RESET}")

# Test 14: Get recommendations
r = requests.get(f"{BASE_URL}/recommend/{USER_ID}", headers=HEADERS)
test("14. Get recommendations", r.status_code == 200, f"count={len(r.json().get('recommended_videos', []))}")

# ==================== PHASE 6: ROADMAPS ====================
print(f"\n{BOLD}PHASE 6: ROADMAPS{RESET}")

# Test 15: Get roadmap options
r = requests.get(f"{BASE_URL}/roadmap/options")
test("15. Roadmap options", r.status_code == 200, f"count={len(r.json())}")

# Test 16: Select roadmap
r = requests.post(f"{BASE_URL}/roadmap/select", headers=HEADERS, json={
    "roadmap_id": "python-basics"
})
test("16. Select roadmap", r.status_code == 200, f"roadmap={r.json().get('roadmap_id', 'N/A')}")

# Test 17: Get user roadmaps
r = requests.get(f"{BASE_URL}/roadmap/{USER_ID}", headers=HEADERS)
test("17. Get user roadmaps", r.status_code == 200, f"count={len(r.json())}")

# ==================== PHASE 7: PROGRESS ====================
print(f"\n{BOLD}PHASE 7: PROGRESS{RESET}")

# Test 18: Get progress dashboard
r = requests.get(f"{BASE_URL}/progress/{USER_ID}", headers=HEADERS)
test("18. Progress dashboard", r.status_code == 200, f"data={bool(r.json())}")

# ==================== PHASE 8: CHATBOT ====================
print(f"\n{BOLD}PHASE 8: CHATBOT{RESET}")

# Test 19: Chat greeting
r = requests.post(f"{BASE_URL}/chatbot/", headers=HEADERS, json={
    "message": "Hello!"
})
test("19. Chatbot greeting", r.status_code == 200, f"response={r.json().get('response', '')[:30]}...")

# Test 20: Chat weak areas
r = requests.post(f"{BASE_URL}/chatbot/", headers=HEADERS, json={
    "message": "What are my weak areas?"
})
test("20. Chatbot weak areas", r.status_code == 200, f"response={r.json().get('response', '')[:30]}...")

# ==================== SUMMARY ====================
print(f"""
{BOLD}{'='*60}
📊 TEST SUMMARY
{'='*60}{RESET}
{GREEN}✅ Passed: {results['passed']}/20{RESET}
{RED if results['failed'] > 0 else GREEN}❌ Failed: {results['failed']}/20{RESET}
""")

if results["failed"] > 0:
    print(f"{BOLD}Failed tests:{RESET}")
    for t in results["tests"]:
        if not t["passed"]:
            print(f"  - {t['name']}: {t.get('error', 'Unknown error')}")

print(f"\n{BOLD}Test User:{RESET} {TEST_EMAIL}")
print(f"{BOLD}User ID:{RESET} {USER_ID}")
