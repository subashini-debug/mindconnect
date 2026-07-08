"""
dashboards/psychologist_dashboard.py
---------------------------------------
Dashboard for logged-in psychologists: today's schedule, upcoming
appointments, earnings, patient history, session notes, availability
scheduler, and personal analytics.
"""

import json
from datetime import datetime

import pandas as pd
import streamlit as st

from database.database import get_db
from database.models import Appointment, Psychologist, User, Payment, Review
from utils.helpers import format_currency
from analytics.analytics import revenue_trend_chart, ratings_distribution_chart


def _get_psychologist(db, user_id):
    return db.query(Psychologist).filter(Psychologist.user_id == user_id).first()


def render_psychologist_dashboard():
    db = get_db()
    try:
        psych = _get_psychologist(db, st.session_state.user_id)
        if psych is None:
            st.error("Psychologist profile not found. Please contact support.")
            return

        st.markdown(f"## Welcome, Dr. {st.session_state.user_name.split()[-1]} 👋")
        if not psych.is_approved:
            st.warning("Your profile is pending admin approval. It will not appear in the "
                       "patient-facing directory until approved.")

        today_str = datetime.utcnow().date().isoformat()
        appts = db.query(Appointment).filter(Appointment.psychologist_id == psych.id).all()
        today_appts = [a for a in appts if a.appointment_date == today_str]
        upcoming_appts = [a for a in appts if a.appointment_date >= today_str and a.status != "cancelled"]
        completed = [a for a in appts if a.status == "completed"]

        payments = (
            db.query(Payment)
            .join(Appointment, Payment.appointment_id == Appointment.id)
            .filter(Appointment.psychologist_id == psych.id, Payment.status == "paid")
            .all()
        )
        total_earnings = sum(p.amount for p in payments)

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Today's Sessions", len(today_appts))
        c2.metric("Upcoming Sessions", len(upcoming_appts))
        c3.metric("Completed Sessions", len(completed))
        c4.metric("Total Earnings", format_currency(total_earnings))

        st.divider()
        tabs = st.tabs(["📅 Today & Upcoming", "🗒️ Patient History & Notes",
                         "🕐 Availability", "📊 My Analytics", "👤 Profile"])

        # ---------------- Today & Upcoming ----------------
        with tabs[0]:
            st.markdown("#### Today's Appointments")
            if not today_appts:
                st.info("No appointments scheduled for today.")
            for appt in today_appts:
                patient = db.query(User).get(appt.patient_id)
                with st.container(border=True):
                    cols = st.columns([3, 2, 2, 2])
                    cols[0].markdown(f"**{patient.full_name}**")
                    cols[1].markdown(f"🕐 {appt.appointment_time}")
                    cols[2].markdown(f"`{appt.status.upper()}`")
                    if cols[3].button("Mark Completed", key=f"complete_{appt.id}"):
                        appt.status = "completed"
                        db.commit()
                        st.rerun()

            st.markdown("#### Upcoming Appointments")
            future = [a for a in upcoming_appts if a.appointment_date > today_str]
            if not future:
                st.caption("No further upcoming appointments.")
            for appt in sorted(future, key=lambda a: (a.appointment_date, a.appointment_time))[:10]:
                patient = db.query(User).get(appt.patient_id)
                st.markdown(f"- **{patient.full_name}** — {appt.appointment_date} at {appt.appointment_time} "
                            f"(`{appt.status}`)")

        # ---------------- Patient History & Notes ----------------
        with tabs[1]:
            st.markdown("#### Session History")
            if not completed:
                st.caption("No completed sessions yet.")
            for appt in sorted(completed, key=lambda a: a.appointment_date, reverse=True):
                patient = db.query(User).get(appt.patient_id)
                with st.expander(f"{patient.full_name} — {appt.appointment_date}"):
                    st.markdown(f"**Reason for visit:** {appt.reason_for_visit or 'Not specified'}")
                    notes_key = f"notes_{appt.id}"
                    new_notes = st.text_area("Session Notes (private)", value=appt.notes or "",
                                              key=notes_key, height=100)
                    if st.button("Save Notes", key=f"save_{appt.id}"):
                        appt.notes = new_notes
                        db.commit()
                        st.success("Notes saved.")

        # ---------------- Availability ----------------
        with tabs[2]:
            st.markdown("#### Weekly Availability")
            st.caption("Set the days and time slots you're available for bookings.")
            try:
                current = json.loads(psych.availability_json) if psych.availability_json else {}
            except json.JSONDecodeError:
                current = {}

            days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
            updated_schedule = {}
            for day in days:
                existing_slots = ", ".join(current.get(day, []))
                slots_input = st.text_input(f"{day} (comma-separated times, e.g. 09:00, 14:00)",
                                             value=existing_slots, key=f"avail_{day}")
                if slots_input.strip():
                    updated_schedule[day] = [s.strip() for s in slots_input.split(",") if s.strip()]

            if st.button("Save Availability"):
                psych.availability_json = json.dumps(updated_schedule)
                db.commit()
                st.success("Availability updated.")

        # ---------------- Analytics ----------------
        with tabs[3]:
            st.markdown("#### My Performance")
            rev_data = {}
            for p in payments:
                appt = db.query(Appointment).get(p.appointment_id)
                rev_data.setdefault(appt.appointment_date, 0)
                rev_data[appt.appointment_date] += p.amount
            if rev_data:
                df = pd.DataFrame(sorted(rev_data.items()), columns=["date", "revenue"])
                st.plotly_chart(revenue_trend_chart(df), use_container_width=True)
            else:
                st.caption("No revenue data yet.")

            reviews = db.query(Review).filter(Review.psychologist_id == psych.id).all()
            if reviews:
                counts = pd.Series([r.rating for r in reviews]).value_counts().sort_index()
                df2 = pd.DataFrame({"rating": counts.index, "count": counts.values})
                st.plotly_chart(ratings_distribution_chart(df2), use_container_width=True)
                st.metric("Average Rating", f"{psych.average_rating:.1f} / 5.0")
            else:
                st.caption("No reviews yet.")

        # ---------------- Profile ----------------
        with tabs[4]:
            st.markdown("#### Edit Professional Profile")
            with st.form("psych_profile_form"):
                specialty = st.text_input("Specialty", value=psych.specialty)
                qualifications = st.text_input("Qualifications", value=psych.qualifications or "")
                languages = st.text_input("Languages", value=psych.languages or "")
                years = st.number_input("Years of Experience", min_value=0, max_value=60,
                                         value=psych.years_experience or 0)
                fee = st.number_input("Consultation Fee (USD)", min_value=0.0,
                                       value=float(psych.consultation_fee or 0.0), step=5.0)
                bio = st.text_area("Bio", value=psych.bio or "", height=120)
                save = st.form_submit_button("Save Profile")

            if save:
                psych.specialty = specialty
                psych.qualifications = qualifications
                psych.languages = languages
                psych.years_experience = int(years)
                psych.consultation_fee = float(fee)
                psych.bio = bio
                db.commit()
                st.success("Profile updated successfully.")

    finally:
        db.close()
