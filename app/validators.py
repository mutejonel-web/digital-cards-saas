import re
from typing import Tuple

def validate_email(email: str) -> Tuple[bool, str]:
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if re.match(pattern, email):
        return True, ""
    return False, "Invalid email format"

def validate_phone(phone: str) -> Tuple[bool, str]:
    """Validate phone number"""
    # Accept formats like +1234567890, 1234567890, (123) 456-7890
    pattern = r'^[\d\s\-\+\(\)]{10,}$'
    if re.match(pattern, phone) and len(re.sub(r'\D', '', phone)) >= 10:
        return True, ""
    return False, "Invalid phone number (minimum 10 digits)"

def validate_url(url: str) -> Tuple[bool, str]:
    """Validate URL format"""
    if not url:
        return True, ""  # Optional field
    pattern = r'^https?://[a-zA-Z0-9.-]+'
    if re.match(pattern, url):
        return True, ""
    return False, "Invalid URL. Must start with http:// or https://"

def validate_name(name: str) -> Tuple[bool, str]:
    """Validate name"""
    if len(name.strip()) < 2:
        return False, "Name must be at least 2 characters"
    if len(name) > 100:
        return False, "Name must be less than 100 characters"
    return True, ""

def validate_job_title(title: str) -> Tuple[bool, str]:
    """Validate job title"""
    if len(title.strip()) < 2:
        return False, "Job title must be at least 2 characters"
    if len(title) > 100:
        return False, "Job title must be less than 100 characters"
    return True, ""

def sanitize_username(name: str) -> str:
    """Convert name to valid username"""
    # Remove special characters, convert to lowercase, replace spaces with underscore
    username = name.lower().strip()
    username = re.sub(r'[^a-z0-9_]', '', username)
    # Remove leading/trailing underscores
    username = username.strip('_')
    return username
