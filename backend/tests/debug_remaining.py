"""Debug remaining 4 failed tests with detailed output"""
import requests
import json

BASE_URL = "http://localhost:8000"

# First login
print("=== LOGIN ===")
login_resp = requests.post(f"{BASE_URL}/auth/login", json={
    "email": "test_auth_002@example.com",
    "password": "SecurePass123!"
})
login_data = login_resp.json()
token = login_data.get("access_token")
user_id = login_data.get("user_id")
headers = {"Authorization": f"Bearer {token}"}

print(f"User ID: {user_id}")
print(f"Token OK: {token is not None}")

# VID-03: Test without auth (should return 401)
print("\n=== VID-03: NO AUTH TEST ===")
no_auth_resp = requests.get(f"{BASE_URL}/videos")
print(f"Status: {no_auth_resp.status_code}")
print(f"Expected: 401, Got: {no_auth_resp.status_code}")
print(f"PASS: {no_auth_resp.status_code == 401}")

# VID-01: Video upload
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

# REC-01: Recommendations
print("\n=== REC-01: RECOMMENDATIONS ===")
rec_resp = requests.get(f"{BASE_URL}/recommend/{user_id}", headers=headers)
print(f"Status: {rec_resp.status_code}")
print(f"Response: {rec_resp.text[:1000] if len(rec_resp.text) > 1000 else rec_resp.text}")
