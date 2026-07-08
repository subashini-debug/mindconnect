"""
pages/profile.py
------------------
User profile view/edit, including profile photo upload.
"""

import os
import uuid

import streamlit as st

from database.database import get_db
from database.models import User
from utils.validators import is_valid_phone
from utils.helpers import initials_avatar
from authentication.auth import require_role

UPLOAD_DIR = "assets/images/profile_photos"


def render_profile():
    require_role("patient", "psychologist", "admin")
    st.markdown("## 👤 My Profile")

    db = get_db()
    try:
        user = db.query(User).get(st.session_state.user_id)
        if user is None:
            st.error("User not found.")
            return

        col1, col2 = st.columns([1, 3])
        with col1:
            if user.profile_photo and os.path.exists(user.profile_photo):
                st.image(user.profile_photo, width=120)
            else:
                st.markdown(
                    f"<div style='width:100px;height:100px;border-radius:50%;background:#2563EB;"
                    f"display:flex;align-items:center;justify-content:center;color:white;"
                    f"font-size:1.8rem;font-weight:700;'>{initials_avatar(user.full_name)}</div>",
                    unsafe_allow_html=True,
                )
            uploaded = st.file_uploader("Upload profile photo", type=["png", "jpg", "jpeg"])
            if uploaded is not None:
                os.makedirs(UPLOAD_DIR, exist_ok=True)
                ext = uploaded.name.split(".")[-1]
                file_path = os.path.join(UPLOAD_DIR, f"user_{user.id}_{uuid.uuid4().hex[:8]}.{ext}")
                with open(file_path, "wb") as f:
                    f.write(uploaded.getbuffer())
                user.profile_photo = file_path
                db.commit()
                st.success("Profile photo updated.")
                st.rerun()

        with col2:
            with st.form("profile_form"):
                full_name = st.text_input("Full Name", value=user.full_name)
                phone = st.text_input("Phone", value=user.phone or "")
                gender = st.selectbox(
                    "Gender", ["Prefer not to say", "Female", "Male", "Non-binary"],
                    index=["Prefer not to say", "Female", "Male", "Non-binary"].index(user.gender)
                    if user.gender in ["Prefer not to say", "Female", "Male", "Non-binary"] else 0
                )
                dob = st.text_input("Date of Birth (YYYY-MM-DD)", value=user.date_of_birth or "")
                st.text_input("Email", value=user.email, disabled=True)
                save = st.form_submit_button("Save Changes", type="primary")

            if save:
                if phone and not is_valid_phone(phone):
                    st.error("Please enter a valid phone number.")
                else:
                    user.full_name = full_name.strip() or user.full_name
                    user.phone = phone.strip() if phone else None
                    user.gender = gender
                    user.date_of_birth = dob.strip() if dob else None
                    db.commit()
                    st.session_state.user_name = user.full_name
                    st.success("Profile updated successfully.")
                    st.rerun()

    finally:
        db.close()
