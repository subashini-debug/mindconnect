"""
authentication/login.py
-------------------------
Renders the login form and handles authentication.
"""

import streamlit as st

from authentication.auth import authenticate, login_user
from utils.validators import is_valid_email


def render_login():
    st.markdown("### Welcome back")
    st.caption("Log in to continue your journey with MindConnect.")

    with st.form("login_form", clear_on_submit=False):
        email = st.text_input("Email", placeholder="you@example.com")
        password = st.text_input("Password", type="password", placeholder="••••••••")
        col1, col2 = st.columns([1, 1])
        with col1:
            submitted = st.form_submit_button("Log In", use_container_width=True)
        with col2:
            demo = st.form_submit_button("Use Demo Patient", use_container_width=True)

    if demo:
        email, password = "jordan@example.com", "Patient@123"
        submitted = True

    if submitted:
        if not email or not password:
            st.error("Please enter both email and password.")
            return
        if not is_valid_email(email):
            st.error("Please enter a valid email address.")
            return

        user = authenticate(email, password)
        if user is None:
            st.error("Invalid email or password. Please try again.")
        else:
            login_user(user)
            st.success(f"Welcome back, {user.full_name.split()[0]}!")
            st.rerun()

    st.divider()
    st.caption("Don't have an account? Use the **Register** tab above.")
    with st.expander("Demo credentials"):
        st.code(
            "Admin:        admin@mindconnect.com / Admin@123\n"
            "Psychologist: chen@mindconnect.com / Psych@123\n"
            "Patient:      jordan@example.com / Patient@123",
            language="text",
        )
