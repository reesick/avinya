"""Debug failed tests with detailed output"""
import requests
import json

BASE_URL = "http://localhost:8000"

# First login
print("=== LOGIN ===")
login_resp = requests.post(f"{BASE_URL}/auth/login", json={
    "email": "test_auth_002@example.com",
    "password": "SecurePass123!"
})
print(f"Status: {login_resp.status_code}")
login_data = login_resp.json()
print(f"Response: {json.dumps(login_data, indent=2)}")

token = login_data.get("access_token")
user_id = login_data.get("user_id")
headers = {"Authorization": f"Bearer {token}"}

print(f"\nUser ID: {user_id}")
print(f"Token: {token[:30]}...")

# Test VID-01: Video upload
print("\n=== VID-01: VIDEO UPLOAD ===")
upload_resp = requests.post(f"{BASE_URL}/videos/upload", 
    headers=headers,
    data={
        "title": "Debug Test Video",
        "description": "Testing upload",
        "category": "Programming",
        "difficulty": "beginner",
        "tags": "test,debug",
        "duration": 300,
        "video_url": "https://example.com/test.mp4"
    }
)
print(f"Status: {upload_resp.status_code}")
print(f"Response: {upload_resp.text}")

# Test REC-01: Recommendations
print("\n=== REC-01: RECOMMENDATIONS ===")
rec_resp = requests.get(f"{BASE_URL}/recommend/{user_id}", headers=headers)
print(f"Status: {rec_resp.status_code}")
print(f"Response: {rec_resp.text[:500]}...")

# Test ROAD-02: Select roadmap
print("\n=== ROAD-02: SELECT ROADMAP ===")
road_resp = requests.post(f"{BASE_URL}/roadmap/select",
    headers={**headers, "Content-Type": "application/json"},
    json={"user_id": user_id, "roadmap_id": "python-basics"}
)
print(f"Status: {road_resp.status_code}")
print(f"Response: {road_resp.text}")

# Test PROG-01: Progress
print("\n=== PROG-01: PROGRESS ===")
prog_resp = requests.get(f"{BASE_URL}/progress/{user_id}", headers=headers)
print(f"Status: {prog_resp.status_code}")
print(f"Response: {prog_resp.text}")

# Test CHAT-01: Chatbot
print("\n=== CHAT-01: CHATBOT ===")
chat_resp = requests.post(f"{BASE_URL}/chatbot/",
    headers={**headers, "Content-Type": "application/json"},
    json={"user_id": user_id, "message": "hello"}
)
print(f"Status: {chat_resp.status_code}")
print(f"Response: {chat_resp.text}")
