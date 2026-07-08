"""
authentication/register.py
----------------------------
Renders the registration form for new patients and psychologists, with
input validation and secure password storage.
"""

import streamlit as st

from authentication.auth import hash_password, login_user
from database.database import get_db
from database.models import User, Psychologist
from utils.validators import is_valid_email, is_strong_password


def render_register():
    st.markdown("### Create your account")
    st.caption("Join MindConnect as a patient seeking support, or as a licensed psychologist.")

    account_type = st.radio(
        "I am registering as a:", ["Patient", "Psychologist"], horizontal=True
    )

    with st.form("register_form"):
        full_name = st.text_input("Full Name")
        email = st.text_input("Email")
        phone = st.text_input("Phone Number (optional)")
        gender = st.selectbox("Gender", ["Prefer not to say", "Female", "Male", "Non-binary"])
        password = st.text_input("Password", type="password",
                                  help="At least 8 characters, with letters and numbers.")
        confirm_password = st.text_input("Confirm Password", type="password")

        specialty = qualifications = languages = None
        years_experience = 0
        fee = 0.0
        if account_type == "Psychologist":
            st.markdown("**Professional Details**")
            specialty = st.text_input("Primary Specialty", placeholder="e.g. Anxiety & Stress")
            qualifications = st.text_input("Qualifications", placeholder="e.g. Ph.D. Clinical Psychology")
            languages = st.text_input("Languages Spoken (comma separated)", placeholder="English, Spanish")
            years_experience = st.number_input("Years of Experience", min_value=0, max_value=60, step=1)
            fee = st.number_input("Consultation Fee (USD)", min_value=0.0, step=5.0)

        agree = st.checkbox("I agree to the Terms of Service and Privacy Policy")
        submitted = st.form_submit_button("Create Account", use_container_width=True)

    if submitted:
        # ---- Validation ----
        if not full_name or not email or not password:
            st.error("Please fill in all required fields.")
            return
        if not is_valid_email(email):
            st.error("Please enter a valid email address.")
            return
        if not is_strong_password(password):
            st.error("Password must be at least 8 characters and include letters and numbers.")
            return
        if password != confirm_password:
            st.error("Passwords do not match.")
            return
        if not agree:
            st.error("You must agree to the Terms of Service to continue.")
            return

        db = get_db()
        try:
            existing = db.query(User).filter(User.email == email.strip().lower()).first()
            if existing:
                st.error("An account with this email already exists.")
                return

            role = "psychologist" if account_type == "Psychologist" else "patient"
            new_user = User(
                full_name=full_name.strip(),
                email=email.strip().lower(),
                password_hash=hash_password(password),
                role=role,
                phone=phone.strip() if phone else None,
                gender=gender,
            )
            db.add(new_user)
            db.flush()

            if role == "psychologist":
                new_psych = Psychologist(
                    user_id=new_user.id,
                    specialty=specialty or "General Counseling",
                    qualifications=qualifications,
                    languages=languages,
                    years_experience=int(years_experience),
                    consultation_fee=float(fee),
                    is_approved=False,  # requires admin approval before listing
                )
                db.add(new_psych)

            db.commit()
            db.refresh(new_user)

            if role == "psychologist":
                st.success(
                    "Account created! Your psychologist profile is pending "
                    "admin approval before it appears in the directory."
                )
            else:
                st.success("Account created successfully! Logging you in...")

            login_user(new_user)
            st.rerun()

        except Exception as exc:
            db.rollback()
            st.error(f"Something went wrong while creating your account: {exc}")
        finally:
            db.close()
