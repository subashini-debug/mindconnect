"""
app.py
-------
MindConnect — main Streamlit application entry point.

Responsible for:
    - Page configuration
    - Loading custom CSS theme
    - Initializing the database (creating tables + seeding demo data on first run)
    - Managing session state and authentication-gated sidebar navigation
    - Routing to the correct page/dashboard module based on the selected
      navigation item and the logged-in user's role
"""

import os

import streamlit as st
from dotenv import load_dotenv

load_dotenv()

from database.database import init_db, get_db
from database.models import User
from authentication.auth import init_session_state, is_authenticated, logout_user
from utils.helpers import initials_avatar

# ---------------------------------------------------------------------------
# Page config — must be the first Streamlit call
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="MindConnect — Virtual Mental Health Platform",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Load custom CSS
# ---------------------------------------------------------------------------
def load_css():
    css_path = os.path.join("assets", "css", "style.css")
    if os.path.exists(css_path):
        with open(css_path) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


load_css()

# ---------------------------------------------------------------------------
# Initialize database (idempotent) and session state
# ---------------------------------------------------------------------------
init_db()
init_session_state()

# Auto-seed demo data on first run if the DB is empty (safe no-op afterward).
try:
    _db = get_db()
    if _db.query(User).count() == 0:
        from database.seed import seed
        _db.close()
        seed()
    else:
        _db.close()
except Exception as _exc:
    st.warning(f"Database initialization notice: {_exc}")


# ---------------------------------------------------------------------------
# Sidebar navigation
# ---------------------------------------------------------------------------
def build_nav_items():
    """Return the list of (label, icon) nav items available for the current
    user's role."""
    if not is_authenticated():
        return [("Home", "🏠")]

    role = st.session_state.user_role
    common = [("Home", "🏠")]

    if role == "patient":
        common += [
            ("Dashboard", "📊"),
            ("Psychologists", "🔎"),
            ("Appointments", "📅"),
            ("Chat", "💬"),
            ("Video Consultation", "🎥"),
            ("Payments", "💳"),
            ("AI Assistant", "🤖"),
            ("Profile", "👤"),
            ("Settings", "⚙️"),
        ]
    elif role == "psychologist":
        common += [
            ("Dashboard", "📊"),
            ("Chat", "💬"),
            ("Video Consultation", "🎥"),
            ("Profile", "👤"),
            ("Settings", "⚙️"),
        ]
    elif role == "admin":
        common += [
            ("Dashboard", "📊"),
            ("Settings", "⚙️"),
        ]
    return common


with st.sidebar:
    st.markdown(
        "<h2 style='margin-bottom:0;'>🧠 MindConnect</h2>"
        "<p style='color:#64748B;margin-top:0;font-size:0.85rem;'>Your mind, supported.</p>",
        unsafe_allow_html=True,
    )
    st.divider()

    if is_authenticated():
        st.markdown(
            f"<div style='display:flex;align-items:center;gap:10px;margin-bottom:10px;'>"
            f"<div style='width:40px;height:40px;border-radius:50%;background:#2563EB;"
            f"display:flex;align-items:center;justify-content:center;color:white;font-weight:700;'>"
            f"{initials_avatar(st.session_state.user_name)}</div>"
            f"<div><b>{st.session_state.user_name}</b><br>"
            f"<span style='font-size:0.8em;color:#64748B;text-transform:capitalize;'>{st.session_state.user_role}</span></div>"
            f"</div>",
            unsafe_allow_html=True,
        )

    nav_items = build_nav_items()
    labels = [f"{icon} {label}" for label, icon in nav_items]
    current_label = f"{dict((l, i) for l, i in nav_items).get(st.session_state.current_page, '🏠')} {st.session_state.current_page}"
    try:
        default_index = [label for label, _ in nav_items].index(st.session_state.current_page)
    except ValueError:
        default_index = 0

    selected = st.radio("Navigate", labels, index=default_index, label_visibility="collapsed")
    selected_page = selected.split(" ", 1)[1]
    st.session_state.current_page = selected_page

    st.divider()
    if is_authenticated():
        if st.button("🚪 Log Out", use_container_width=True):
            logout_user()
            st.rerun()
    st.caption("© 2026 MindConnect. Not a substitute for emergency services.")


# ---------------------------------------------------------------------------
# Routing
# ---------------------------------------------------------------------------
page = st.session_state.current_page

if page == "Home":
    from pages.home import render_home
    render_home()

elif page == "Dashboard":
    role = st.session_state.user_role
    if role == "patient":
        from dashboards.patient_dashboard import render_patient_dashboard
        render_patient_dashboard()
    elif role == "psychologist":
        from dashboards.psychologist_dashboard import render_psychologist_dashboard
        render_psychologist_dashboard()
    elif role == "admin":
        from dashboards.admin_dashboard import render_admin_dashboard
        render_admin_dashboard()

elif page == "Psychologists":
    from pages.psychologists import render_psychologists
    render_psychologists()

elif page == "Appointments":
    from pages.appointments import render_appointments
    render_appointments()

elif page == "Chat":
    from pages.chat import render_chat
    render_chat()

elif page == "Video Consultation":
    from pages.video_consultation import render_video_consultation
    render_video_consultation()

elif page == "Payments":
    from pages.payments import render_payments
    render_payments()

elif page == "AI Assistant":
    from pages.faq import render_faq
    render_faq()

elif page == "Profile":
    from pages.profile import render_profile
    render_profile()

elif page == "Settings":
    from pages.settings import render_settings
    render_settings()

else:
    st.error("Page not found.")
