"""
authentication/auth.py
-----------------------
Core authentication utilities: password hashing/verification, session
management helpers, and a simple auth-required decorator pattern for
Streamlit pages.
"""

import bcrypt
import streamlit as st

from database.database import get_db
from database.models import User


# ---------------------------------------------------------------------------
# Password utilities
# ---------------------------------------------------------------------------
def hash_password(plain_password: str) -> str:
    """Hash a plaintext password using bcrypt."""
    return bcrypt.hashpw(plain_password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain_password: str, password_hash: str) -> bool:
    """Verify a plaintext password against a stored bcrypt hash."""
    try:
        return bcrypt.checkpw(plain_password.encode("utf-8"), password_hash.encode("utf-8"))
    except (ValueError, AttributeError):
        return False


# ---------------------------------------------------------------------------
# Session management (Streamlit session_state based)
# ---------------------------------------------------------------------------
def init_session_state():
    """Ensure required session_state keys exist. Call once at app startup."""
    defaults = {
        "logged_in": False,
        "user_id": None,
        "user_role": None,
        "user_name": None,
        "user_email": None,
        "current_page": "Home",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def login_user(user: User):
    """Populate session_state after a successful authentication."""
    st.session_state.logged_in = True
    st.session_state.user_id = user.id
    st.session_state.user_role = user.role
    st.session_state.user_name = user.full_name
    st.session_state.user_email = user.email


def logout_user():
    """Clear session_state on logout."""
    for key in ["logged_in", "user_id", "user_role", "user_name", "user_email"]:
        st.session_state[key] = False if key == "logged_in" else None
    st.session_state.current_page = "Home"


def is_authenticated() -> bool:
    return bool(st.session_state.get("logged_in", False))


def require_role(*roles):
    """Guard clause for pages that require a specific role. Renders a warning
    and stops execution of the calling script if the check fails.

    Usage:
        require_role("admin")
        require_role("patient", "psychologist")
    """
    if not is_authenticated():
        st.warning("Please log in to access this page.")
        st.stop()
    if st.session_state.user_role not in roles:
        st.error("You do not have permission to view this page.")
        st.stop()


def authenticate(email: str, password: str):
    """Attempt to authenticate a user by email/password.

    Returns the User object on success, or None on failure.
    """
    db = get_db()
    try:
        user = db.query(User).filter(User.email == email.strip().lower()).first()
        if user is None:
            return None
        if not user.is_active:
            return None
        if verify_password(password, user.password_hash):
            return user
        return None
    finally:
        db.close()
