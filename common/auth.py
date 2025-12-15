"""Shared authentication module for Sharp Suite apps"""
import streamlit as st
import requests
import secrets
from datetime import datetime, timedelta
from .config import (
    SUPABASE_URL, SUPABASE_ANON_KEY, SUPABASE_SERVICE_KEY,
    GOD_PASSWORD, APP_URLS, SESSION_EXPIRY_HOURS
)


def init_session_state(extra_defaults=None):
    """Initialize common session state variables"""
    defaults = {
        'authenticated': False,
        'user': None,
        'is_god': False,
        'session_token': None,
        'user_plan': 'free',
        'working_on': None,
    }
    if extra_defaults:
        defaults.update(extra_defaults)
    
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def create_session(user_id: str, email: str, device: str = "web") -> str:
    """Create a new session in Supabase and return token"""
    token = secrets.token_urlsafe(32)
    try:
        requests.post(
            f"{SUPABASE_URL}/rest/v1/sessions",
            headers={
                "apikey": SUPABASE_ANON_KEY,
                "Authorization": f"Bearer {SUPABASE_SERVICE_KEY}",
                "Content-Type": "application/json",
                "Prefer": "return=minimal"
            },
            json={
                "user_id": user_id,
                "token": token,
                "ip_address": "unknown",
                "device_hash": device,
                "is_active": True,
                "expires_at": (datetime.utcnow() + timedelta(hours=SESSION_EXPIRY_HOURS)).isoformat()
            },
            timeout=10
        )
    except Exception:
        pass
    return token


def supabase_sign_in(email: str, password: str) -> dict:
    """Sign in with Supabase email/password"""
    try:
        r = requests.post(
            f"{SUPABASE_URL}/auth/v1/token?grant_type=password",
            headers={
                "apikey": SUPABASE_ANON_KEY,
                "Content-Type": "application/json"
            },
            json={"email": email, "password": password},
            timeout=10
        )
        data = r.json()
        if r.status_code == 200 and data.get("access_token"):
            user = data.get("user", {})
            return {
                "success": True,
                "user": user,
                "session_token": create_session(user.get("id"), email)
            }
        return {"success": False, "message": data.get("error_description") or "Invalid credentials"}
    except Exception as e:
        return {"success": False, "message": str(e)}


def supabase_sign_up(email: str, password: str) -> dict:
    """Sign up with Supabase"""
    try:
        r = requests.post(
            f"{SUPABASE_URL}/auth/v1/signup",
            headers={
                "apikey": SUPABASE_ANON_KEY,
                "Content-Type": "application/json"
            },
            json={"email": email, "password": password},
            timeout=10
        )
        data = r.json()
        if r.status_code == 200 and data.get("user"):
            return {"success": True, "message": "Check your email to confirm!"}
        return {"success": False, "message": data.get("error_description") or "Sign up failed"}
    except Exception as e:
        return {"success": False, "message": str(e)}


def validate_session_token(token: str) -> dict | None:
    """Validate a session token and return user info"""
    if not token:
        return None
    try:
        r = requests.get(
            f"{SUPABASE_URL}/rest/v1/sessions?token=eq.{token}&is_active=eq.true",
            headers={
                "apikey": SUPABASE_ANON_KEY,
                "Authorization": f"Bearer {SUPABASE_SERVICE_KEY}"
            },
            timeout=10
        )
        if r.status_code == 200 and r.json():
            session = r.json()[0]
            expires = datetime.fromisoformat(session["expires_at"].replace("Z", "+00:00"))
            if expires.replace(tzinfo=None) > datetime.utcnow():
                # Get user profile
                ur = requests.get(
                    f"{SUPABASE_URL}/rest/v1/user_profiles?id=eq.{session['user_id']}",
                    headers={
                        "apikey": SUPABASE_ANON_KEY,
                        "Authorization": f"Bearer {SUPABASE_SERVICE_KEY}"
                    },
                    timeout=10
                )
                if ur.status_code == 200 and ur.json():
                    p = ur.json()[0]
                    return {
                        "user_id": session["user_id"],
                        "email": p.get("email"),
                        "plan": p.get("plan", "free"),
                        "token": token
                    }
    except Exception:
        pass
    return None


def check_url_auth() -> bool:
    """Check for auth token in URL query params"""
    token = st.query_params.get("auth")
    if token and not st.session_state.authenticated:
        user_info = validate_session_token(token)
        if user_info:
            st.session_state.authenticated = True
            st.session_state.user = {"email": user_info["email"], "id": user_info["user_id"]}
            st.session_state.session_token = token
            st.session_state.user_plan = user_info.get("plan", "free")
            st.session_state.is_god = user_info.get("plan") == "god"
            return True
    return False


def god_login() -> None:
    """Log in as GOD user"""
    st.session_state.authenticated = True
    st.session_state.is_god = True
    st.session_state.user = {"email": "GOD", "id": "god"}
    st.session_state.session_token = secrets.token_urlsafe(32)
    st.session_state.user_plan = "god"


def check_god_password(password: str) -> bool:
    """Check if password matches GOD password"""
    return password == GOD_PASSWORD


def logout() -> None:
    """Clear all session state"""
    for key in list(st.session_state.keys()):
        del st.session_state[key]


def get_user_email() -> str:
    """Get current user's email"""
    if st.session_state.user:
        return st.session_state.user.get("email", "User")
    return "GOD" if st.session_state.is_god else "User"


def get_user_id() -> str | None:
    """Get current user's ID"""
    if st.session_state.user:
        return st.session_state.user.get("id")
    return "god" if st.session_state.is_god else None


def build_app_url(app_name: str) -> str:
    """Build URL with auth token for cross-app navigation"""
    base = APP_URLS.get(app_name, "")
    token = st.session_state.get("session_token", "")
    return f"{base}?auth={token}" if base and token else base


def log_usage(app: str, action: str, tokens_used: int = 0) -> None:
    """Log usage to Supabase"""
    user_id = get_user_id()
    session_id = st.session_state.get("session_token")
    try:
        requests.post(
            f"{SUPABASE_URL}/rest/v1/usage_logs",
            headers={
                "apikey": SUPABASE_ANON_KEY,
                "Authorization": f"Bearer {SUPABASE_SERVICE_KEY}",
                "Content-Type": "application/json",
                "Prefer": "return=minimal"
            },
            json={
                "user_id": user_id,
                "session_id": session_id,
                "app": app,
                "action": action,
                "tokens_used": tokens_used
            },
            timeout=5
        )
    except Exception:
        pass


def submit_feedback(app: str, feedback_type: str, message: str) -> bool:
    """Submit user feedback to Supabase"""
    try:
        r = requests.post(
            f"{SUPABASE_URL}/rest/v1/user_feedback",
            headers={
                "apikey": SUPABASE_ANON_KEY,
                "Authorization": f"Bearer {SUPABASE_SERVICE_KEY}",
                "Content-Type": "application/json",
                "Prefer": "return=minimal"
            },
            json={
                "user_id": get_user_id(),
                "app": app,
                "feedback_type": feedback_type,
                "rating": 4,
                "message": message,
                "email": get_user_email()
            },
            timeout=10
        )
        return r.status_code in [200, 201]
    except Exception:
        return False


def require_god_only() -> bool:
    """Check if current user is GOD, return False and show error if not"""
    if not st.session_state.is_god:
        st.error("🔒 This app is restricted to admin access only.")
        return False
    return True
