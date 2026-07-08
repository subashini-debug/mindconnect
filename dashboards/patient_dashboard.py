"""
dashboards/patient_dashboard.py
---------------------------------
Home dashboard shown to logged-in patients: upcoming appointments, quick
stats, notifications, and shortcuts to key actions.
"""

from datetime import datetime

import streamlit as st

from database.database import get_db
from database.models import Appointment, Psychologist, User, Notification
from utils.helpers import format_datetime


def render_patient_dashboard():
    st.markdown(f"## Welcome back, {st.session_state.user_name.split()[0]} 👋")
    st.caption("Here's an overview of your mental wellness journey.")

    db = get_db()
    try:
        patient_id = st.session_state.user_id
        today_str = datetime.utcnow().date().isoformat()

        all_appts = (
            db.query(Appointment)
            .filter(Appointment.patient_id == patient_id)
            .order_by(Appointment.appointment_date.desc())
            .all()
        )

        upcoming = [a for a in all_appts if a.appointment_date >= today_str and a.status in ("pending", "confirmed")]
        completed = [a for a in all_appts if a.status == "completed"]

        # ---- Quick stats ----
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Upcoming Sessions", len(upcoming))
        col2.metric("Completed Sessions", len(completed))
        col3.metric("Total Bookings", len(all_appts))
        unread_notes = db.query(Notification).filter(
            Notification.user_id == patient_id, Notification.is_read == False  # noqa: E712
        ).count()
        col4.metric("Unread Notifications", unread_notes)

        st.divider()

        left, right = st.columns([2, 1])

        with left:
            st.markdown("#### 📅 Upcoming Appointments")
            if not upcoming:
                st.info("You have no upcoming appointments. Browse our psychologists to book one!")
            else:
                for appt in sorted(upcoming, key=lambda a: (a.appointment_date, a.appointment_time))[:5]:
                    psych = db.query(Psychologist).get(appt.psychologist_id)
                    psych_user = db.query(User).get(psych.user_id) if psych else None
                    name = psych_user.full_name if psych_user else "Unknown"
                    with st.container(border=True):
                        c1, c2, c3 = st.columns([3, 2, 1])
                        c1.markdown(f"**{name}**  \n{psych.specialty if psych else ''}")
                        c2.markdown(f"🗓️ {appt.appointment_date}  \n🕐 {appt.appointment_time}")
                        c3.markdown(f"`{appt.status.upper()}`")

        with right:
            st.markdown("#### 🔔 Recent Notifications")
            notes = (
                db.query(Notification)
                .filter(Notification.user_id == patient_id)
                .order_by(Notification.created_at.desc())
                .limit(5)
                .all()
            )
            if not notes:
                st.caption("No notifications yet.")
            for n in notes:
                icon = {"appointment": "📅", "payment": "💳", "system": "⚙️"}.get(n.category, "🔔")
                st.markdown(f"{icon} **{n.title}**  \n<span style='color:#64748B;font-size:0.85em'>{n.message}</span>",
                            unsafe_allow_html=True)
                st.markdown("---")

        st.divider()
        st.markdown("#### Quick Actions")
        a1, a2, a3, a4 = st.columns(4)
        if a1.button("🔎 Find a Psychologist", use_container_width=True):
            st.session_state.current_page = "Psychologists"
            st.rerun()
        if a2.button("💬 Open Chat", use_container_width=True):
            st.session_state.current_page = "Chat"
            st.rerun()
        if a3.button("🎥 Video Consultation", use_container_width=True):
            st.session_state.current_page = "Video Consultation"
            st.rerun()
        if a4.button("🧠 Ask the AI Assistant", use_container_width=True):
            st.session_state.current_page = "AI Assistant"
            st.rerun()

    finally:
        db.close()
