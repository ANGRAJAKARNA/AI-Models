"""
Authentication and Analytics Utilities.

Handles user registration, login, session management, and page visit tracking.
"""

import json
import os
import re
import hashlib
from datetime import datetime
from typing import Optional

# File paths
DATA_DIR = "data"
USERS_FILE = os.path.join(DATA_DIR, "users.json")
ANALYTICS_FILE = os.path.join(DATA_DIR, "analytics.json")

# Admin credentials (hardcoded as per requirements)
ADMIN_USERNAME = "ADMIN"
ADMIN_PASSWORD = "admin123"


def _ensure_data_dir():
    """Ensure data directory exists."""
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)


def _load_users() -> list[dict]:
    """Load users from JSON file."""
    _ensure_data_dir()
    if not os.path.exists(USERS_FILE):
        return []
    try:
        with open(USERS_FILE, 'r') as f:
            return json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        return []


def _save_users(users: list[dict]):
    """Save users to JSON file."""
    _ensure_data_dir()
    with open(USERS_FILE, 'w') as f:
        json.dump(users, f, indent=2)


def _load_analytics() -> dict:
    """Load analytics from JSON file."""
    _ensure_data_dir()
    if not os.path.exists(ANALYTICS_FILE):
        return {"page_visits": {}, "user_sessions": {}}
    try:
        with open(ANALYTICS_FILE, 'r') as f:
            return json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        return {"page_visits": {}, "user_sessions": {}}


def _save_analytics(analytics: dict):
    """Save analytics to JSON file."""
    _ensure_data_dir()
    with open(ANALYTICS_FILE, 'w') as f:
        json.dump(analytics, f, indent=2)


def hash_password(password: str) -> str:
    """Hash password using SHA-256."""
    return hashlib.sha256(password.encode()).hexdigest()


def validate_email(email: str) -> bool:
    """Validate email format."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_password(password: str) -> tuple[bool, str]:
    """
    Validate password strength.
    Returns (is_valid, error_message)
    """
    if len(password) < 6:
        return False, "Password must be at least 6 characters long"
    return True, ""


def register_user(name: str, email: str, password: str) -> tuple[bool, str]:
    """
    Register a new user.
    
    Args:
        name: User's full name
        email: User's email address
        password: User's password (will be hashed)
    
    Returns:
        (success, message) tuple
    """
    # Validate inputs
    if not name or len(name.strip()) < 2:
        return False, "Name must be at least 2 characters"
    
    if not validate_email(email):
        return False, "Invalid email format"
    
    is_valid, error_msg = validate_password(password)
    if not is_valid:
        return False, error_msg
    
    users = _load_users()
    
    # Check if email already exists
    email_lower = email.lower().strip()
    if any(u['email'].lower() == email_lower for u in users):
        return False, "Email already registered"
    
    # Create new user
    new_user = {
        "id": len(users) + 1,
        "name": name.strip(),
        "email": email_lower,
        "password": password,  # Store plain text as per requirement (for admin to see)
        "password_hash": hash_password(password),
        "created_at": datetime.now().isoformat(),
        "last_login": None
    }
    
    users.append(new_user)
    _save_users(users)
    
    # Initialize analytics for user
    analytics = _load_analytics()
    analytics["page_visits"][email_lower] = {}
    analytics["user_sessions"][email_lower] = []
    _save_analytics(analytics)
    
    return True, "Registration successful! Please login."


def authenticate_user(email: str, password: str) -> tuple[bool, Optional[dict], str]:
    """
    Authenticate a user.
    
    Args:
        email: User's email
        password: User's password
    
    Returns:
        (success, user_data, message) tuple
    """
    # Check admin login
    if email.upper() == ADMIN_USERNAME and password == ADMIN_PASSWORD:
        return True, {
            "id": 0,
            "name": "Administrator",
            "email": "admin@system",
            "is_admin": True
        }, "Admin login successful"
    
    users = _load_users()
    email_lower = email.lower().strip()
    
    for user in users:
        if user['email'].lower() == email_lower:
            # Check password (compare with plain text as stored)
            if user['password'] == password:
                # Update last login
                user['last_login'] = datetime.now().isoformat()
                _save_users(users)
                
                # Record session
                analytics = _load_analytics()
                if email_lower not in analytics["user_sessions"]:
                    analytics["user_sessions"][email_lower] = []
                analytics["user_sessions"][email_lower].append({
                    "login_time": datetime.now().isoformat(),
                    "pages_visited": []
                })
                _save_analytics(analytics)
                
                return True, {
                    "id": user['id'],
                    "name": user['name'],
                    "email": user['email'],
                    "is_admin": False
                }, "Login successful"
            else:
                return False, None, "Incorrect password"
    
    return False, None, "Email not registered"


def track_page_visit(email: str, page_name: str):
    """
    Track a page visit for analytics.
    
    Args:
        email: User's email
        page_name: Name of the page visited
    """
    if not email or email == "admin@system":
        return
    
    email_lower = email.lower()
    analytics = _load_analytics()
    
    # Initialize if needed
    if email_lower not in analytics["page_visits"]:
        analytics["page_visits"][email_lower] = {}
    
    if page_name not in analytics["page_visits"][email_lower]:
        analytics["page_visits"][email_lower][page_name] = {
            "count": 0,
            "visits": []
        }
    
    # Update visit count and log
    analytics["page_visits"][email_lower][page_name]["count"] += 1
    analytics["page_visits"][email_lower][page_name]["visits"].append(
        datetime.now().isoformat()
    )
    
    # Also update current session
    if email_lower in analytics["user_sessions"] and analytics["user_sessions"][email_lower]:
        current_session = analytics["user_sessions"][email_lower][-1]
        if "pages_visited" not in current_session:
            current_session["pages_visited"] = []
        current_session["pages_visited"].append({
            "page": page_name,
            "time": datetime.now().isoformat()
        })
    
    _save_analytics(analytics)


def get_all_users() -> list[dict]:
    """Get all registered users for admin view."""
    return _load_users()


def update_user(user_id: int, name: str = None, email: str = None, password: str = None) -> tuple[bool, str]:
    """
    Update user details.
    
    Args:
        user_id: ID of user to update
        name: New name (optional)
        email: New email (optional)
        password: New password (optional)
    
    Returns:
        (success, message) tuple
    """
    users = _load_users()
    
    for user in users:
        if user['id'] == user_id:
            if name and len(name.strip()) >= 2:
                user['name'] = name.strip()
            
            if email:
                if not validate_email(email):
                    return False, "Invalid email format"
                # Check if email already used by another user
                email_lower = email.lower().strip()
                if any(u['email'].lower() == email_lower and u['id'] != user_id for u in users):
                    return False, "Email already in use"
                user['email'] = email_lower
            
            if password:
                is_valid, error_msg = validate_password(password)
                if not is_valid:
                    return False, error_msg
                user['password'] = password
                user['password_hash'] = hash_password(password)
            
            _save_users(users)
            return True, "User updated successfully"
    
    return False, "User not found"


def delete_user(user_id: int) -> tuple[bool, str]:
    """
    Delete a user.
    
    Args:
        user_id: ID of user to delete
    
    Returns:
        (success, message) tuple
    """
    users = _load_users()
    
    for i, user in enumerate(users):
        if user['id'] == user_id:
            email = user['email']
            users.pop(i)
            _save_users(users)
            
            # Clean up analytics
            analytics = _load_analytics()
            if email in analytics["page_visits"]:
                del analytics["page_visits"][email]
            if email in analytics["user_sessions"]:
                del analytics["user_sessions"][email]
            _save_analytics(analytics)
            
            return True, "User deleted successfully"
    
    return False, "User not found"


def get_analytics_summary() -> dict:
    """Get analytics summary for admin dashboard."""
    analytics = _load_analytics()
    users = _load_users()
    
    # Build summary
    summary = {
        "total_users": len(users),
        "total_page_visits": 0,
        "page_visit_counts": {},
        "user_activity": []
    }
    
    # Aggregate page visits
    for email, pages in analytics.get("page_visits", {}).items():
        user_visits = 0
        for page_name, data in pages.items():
            count = data.get("count", 0)
            user_visits += count
            summary["total_page_visits"] += count
            
            if page_name not in summary["page_visit_counts"]:
                summary["page_visit_counts"][page_name] = 0
            summary["page_visit_counts"][page_name] += count
        
        # Find user name
        user_name = email
        for user in users:
            if user['email'] == email:
                user_name = user['name']
                break
        
        summary["user_activity"].append({
            "email": email,
            "name": user_name,
            "total_visits": user_visits,
            "pages": pages
        })
    
    # Sort by total visits
    summary["user_activity"].sort(key=lambda x: x["total_visits"], reverse=True)
    
    return summary


def get_user_page_visits(email: str) -> dict:
    """Get page visit details for a specific user."""
    analytics = _load_analytics()
    return analytics.get("page_visits", {}).get(email.lower(), {})

