"""
app.py
-------
MindConnect — main Streamlit application entry point.
"""

import os
import streamlit as st

from database.database import init_db, get_db
from database.models import User
from authentication.auth import (
    init_session_state,
    is_authenticated,
    logout_user,
)
from utils.helpers import initials_avatar

# ---------------------------------------------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="MindConnect — Virtual Mental Health Platform",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# LOAD CUSTOM CSS
# ---------------------------------------------------------------------------
def load_css():
    css_path = os.path.join("assets", "css", "style.css")

    if os.path.exists(css_path):
        with open(css_path, "r", encoding="utf-8") as css_file:
            st.markdown(
                f"<style>{css_file.read()}</style>",
                unsafe_allow_html=True,
            )


load_css()

# ---------------------------------------------------------------------------
# INITIALIZE DATABASE
# ---------------------------------------------------------------------------
init_db()
init_session_state()

try:
    db = get_db()

    if db.query(User).count() == 0:
        from database.seed import seed

        db.close()
        seed()
    else:
        db.close()

except Exception as e:
    st.warning(f"Database initialization notice: {e}")