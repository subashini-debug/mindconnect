"""
pages/psychologists.py
------------------------
Public-facing psychologist directory with search, filters, ratings and a
booking entry point.
"""

import streamlit as st

from database.database import get_db
from database.models import Psychologist, User
from utils.helpers import star_rating_display, format_currency
from authentication.auth import require_role


def render_psychologists():
    require_role("patient")

    st.markdown("## 🔎 Find a Psychologist")
    db = get_db()
    try:
        all_specialties = sorted({p.specialty for p in db.query(Psychologist).filter(Psychologist.is_approved == True).all()})  # noqa: E712

        with st.container(border=True):
            c1, c2, c3, c4 = st.columns([2, 2, 2, 2])
            search_term = c1.text_input("Search by name or specialty")
            specialty_filter = c2.selectbox("Specialty", ["All"] + all_specialties)
            max_fee = c3.slider("Max Fee (USD)", 0, 300, 300, step=10)
            min_rating = c4.slider("Minimum Rating", 0.0, 5.0, 0.0, step=0.5)

        query = db.query(Psychologist).filter(Psychologist.is_approved == True)  # noqa: E712
        psychologists = query.all()

        results = []
        for p in psychologists:
            user = db.query(User).get(p.user_id)
            if not user:
                continue
            if specialty_filter != "All" and p.specialty != specialty_filter:
                continue
            if p.consultation_fee > max_fee:
                continue
            if (p.average_rating or 0) < min_rating:
                continue
            if search_term and search_term.lower() not in (user.full_name + p.specialty).lower():
                continue
            results.append((p, user))

        st.caption(f"{len(results)} psychologist(s) found")

        for p, user in results:
            with st.container(border=True):
                col1, col2, col3 = st.columns([1, 3, 2])
                with col1:
                    st.markdown(
                        f"<div style='width:64px;height:64px;border-radius:50%;background:#DBEAFE;"
                        f"display:flex;align-items:center;justify-content:center;font-size:1.4rem;"
                        f"font-weight:600;color:#1E3A8A;'>{user.full_name.split()[0][0]}{user.full_name.split()[-1][0]}</div>",
                        unsafe_allow_html=True,
                    )
                with col2:
                    st.markdown(f"**{user.full_name}**")
                    st.caption(p.specialty)
                    st.markdown(f"{star_rating_display(p.average_rating)} ({p.total_reviews} reviews)")
                    if p.languages:
                        st.caption(f"🗣️ {p.languages}")
                    st.caption(f"🎓 {p.qualifications or 'Licensed practitioner'} · {p.years_experience} yrs experience")
                with col3:
                    st.markdown(f"**{format_currency(p.consultation_fee)}** / session")
                    if st.button("View & Book", key=f"book_{p.id}", use_container_width=True):
                        st.session_state.selected_psychologist_id = p.id
                        st.session_state.current_page = "Appointments"
                        st.rerun()

                with st.expander("About"):
                    st.write(p.bio or "No bio provided yet.")

    finally:
        db.close()
