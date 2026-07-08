"""
pages/home.py
--------------
Public-facing landing page shown before login, and a light welcome view
for logged-in users who navigate back to Home.
"""

import streamlit as st

from authentication.login import render_login
from authentication.register import render_register


def render_home():
    st.markdown(
        """
        <div style='text-align:center; padding: 2rem 0 1rem 0;'>
            <h1 style='font-size:2.6rem; margin-bottom:0;'>🧠 MindConnect</h1>
            <p style='font-size:1.15rem; color:#64748B;'>
                Discover, book, and securely connect with licensed psychologists — anytime, anywhere.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.session_state.get("logged_in"):
        st.success(f"You're logged in as {st.session_state.user_name} ({st.session_state.user_role}).")
        st.info("Use the sidebar to navigate to your dashboard, book appointments, or chat with your psychologist.")
        return

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("#### 🔎 Find the Right Fit")
        st.caption("Search licensed psychologists by specialty, language, price, and availability.")
    with col2:
        st.markdown("#### 🔒 Private & Secure")
        st.caption("End-to-end account security with encrypted password storage and secure messaging.")
    with col3:
        st.markdown("#### 🤖 AI Wellness Support")
        st.caption("Get general wellness guidance and prep questions for your sessions, anytime.")

    st.divider()

    tab_login, tab_register = st.tabs(["Log In", "Register"])
    with tab_login:
        render_login()
    with tab_register:
        render_register()

    st.divider()
    st.caption(
        "⚠️ MindConnect is a booking and communication platform. It is not a substitute for "
        "emergency services. If you are in crisis, please contact your local emergency number "
        "or a crisis line immediately."
    )
