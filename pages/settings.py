"""
pages/settings.py
-------------------
Account settings: change password, notification preferences, theme
selection, and account deactivation.
"""

import streamlit as st

from database.database import get_db
from database.models import User
from authentication.auth import hash_password, verify_password, require_role, logout_user
from utils.validators import is_strong_password


def render_settings():
    require_role("patient", "psychologist", "admin")
    st.markdown("## ⚙️ Settings")

    db = get_db()
    try:
        user = db.query(User).get(st.session_state.user_id)

        tab1, tab2, tab3 = st.tabs(["🔒 Security", "🔔 Notifications", "🎨 Appearance"])

        with tab1:
            st.markdown("#### Change Password")
            with st.form("change_password_form"):
                current_pw = st.text_input("Current Password", type="password")
                new_pw = st.text_input("New Password", type="password")
                confirm_pw = st.text_input("Confirm New Password", type="password")
                submit = st.form_submit_button("Update Password")

            if submit:
                if not verify_password(current_pw, user.password_hash):
                    st.error("Current password is incorrect.")
                elif not is_strong_password(new_pw):
                    st.error("New password must be at least 8 characters with letters and numbers.")
                elif new_pw != confirm_pw:
                    st.error("New passwords do not match.")
                else:
                    user.password_hash = hash_password(new_pw)
                    db.commit()
                    st.success("Password updated successfully.")

            st.divider()
            st.markdown("#### Deactivate Account")
            st.caption("Deactivating your account will log you out and prevent future logins "
                       "until reactivated by an administrator.")
            if st.button("Deactivate My Account", type="secondary"):
                user.is_active = False
                db.commit()
                st.warning("Your account has been deactivated.")
                logout_user()
                st.rerun()

        with tab2:
            st.markdown("#### Notification Preferences")
            email_notifs = st.toggle("Email me about appointment confirmations", value=True)
            reminder_notifs = st.toggle("Email me appointment reminders", value=True)
            marketing_notifs = st.toggle("Send me occasional wellness tips", value=False)
            if st.button("Save Preferences"):
                st.success("Notification preferences saved for this session.")
                st.caption(
                    f"Confirmations: {email_notifs} | Reminders: {reminder_notifs} | "
                    f"Wellness tips: {marketing_notifs}"
                )

        with tab3:
            st.markdown("#### Appearance")
            theme = st.radio("Theme", ["Light", "Dark"], horizontal=True,
                              index=0 if st.session_state.get("theme", "Light") == "Light" else 1)
            if st.button("Apply Theme"):
                st.session_state.theme = theme
                st.success(f"{theme} mode preference saved. Toggle your system/browser theme "
                           f"or Streamlit settings menu (top-right) for full dark mode support.")

    finally:
        db.close()
