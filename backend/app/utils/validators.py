"""
EduTube Input Validators
"""
import re
from typing import List


def validate_email(email: str) -> bool:
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_password(password: str) -> tuple[bool, str]:
    """Validate password strength"""
    if len(password) < 6:
        return False, "Password must be at least 6 characters"
    return True, ""


def validate_difficulty(difficulty: str) -> bool:
    """Validate difficulty level"""
    valid = ["beginner", "intermediate", "advanced"]
    return difficulty.lower() in valid


def validate_duration(preferred_duration: str) -> bool:
    """Validate preferred duration"""
    valid = ["short", "medium", "long", "5-10 min", "10-20 min", "20-30 min", "30+ min"]
    return preferred_duration.lower() in valid


def validate_video_url(url: str) -> bool:
    """Validate video URL format"""
    pattern = r'^https?://.+\.(mp4|webm|m3u8|mov)(\?.*)?$'
    return bool(re.match(pattern, url, re.IGNORECASE))


def sanitize_tags(tags: List[str]) -> List[str]:
    """Sanitize and clean tags"""
    cleaned = []
    for tag in tags:
        # Remove special characters, lowercase, trim
        clean = re.sub(r'[^a-zA-Z0-9\s-]', '', tag).strip().lower()
        if clean and len(clean) <= 50:
            cleaned.append(clean)
    return list(set(cleaned))  # Remove duplicates
