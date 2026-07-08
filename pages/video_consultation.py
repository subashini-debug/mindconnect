"""
pages/video_consultation.py
------------------------------
Professional-looking placeholder UI for video consultations, including a
"Join Meeting" flow and an in-session timer. This does not implement real
WebRTC/video infrastructure — it demonstrates the UX flow and session
management that a real video provider (e.g. Twilio, Daily.co, Zoom SDK)
would be wired into.
"""

import time
from datetime import datetime

import streamlit as st

from database.database import get_db
from database.models import Appointment, Psychologist, User
from authentication.auth import require_role


def render_video_consultation():
    require_role("patient", "psychologist")
    st.markdown("## 🎥 Video Consultation")

    db = get_db()
    try:
        role = st.session_state.user_role
        my_id = st.session_state.user_id
        today_str = datetime.utcnow().date().isoformat()

        if role == "patient":
            appts = db.query(Appointment).filter(
                Appointment.patient_id == my_id,
                Appointment.appointment_date == today_str,
                Appointment.status.in_(["confirmed", "pending"]),
                Appointment.session_type == "video",
            ).all()
        else:
            psych = db.query(Psychologist).filter(Psychologist.user_id == my_id).first()
            appts = db.query(Appointment).filter(
                Appointment.psychologist_id == psych.id if psych else -1,
                Appointment.appointment_date == today_str,
                Appointment.status.in_(["confirmed", "pending"]),
                Appointment.session_type == "video",
            ).all() if psych else []

        if not appts:
            st.info("No video sessions scheduled for today.")
        else:
            for appt in appts:
                other_name = ""
                if role == "patient":
                    psych = db.query(Psychologist).get(appt.psychologist_id)
                    other = db.query(User).get(psych.user_id) if psych else None
                else:
                    other = db.query(User).get(appt.patient_id)
                other_name = other.full_name if other else "Unknown"

                with st.container(border=True):
                    st.markdown(f"### Session with {other_name}")
                    st.caption(f"Scheduled for {appt.appointment_time} today · {appt.duration_minutes} min")

                    session_key = f"session_active_{appt.id}"
                    start_key = f"session_start_{appt.id}"

                    if session_key not in st.session_state:
                        st.session_state[session_key] = False

                    if not st.session_state[session_key]:
                        if st.button("🎬 Join Meeting", key=f"join_{appt.id}", type="primary"):
                            st.session_state[session_key] = True
                            st.session_state[start_key] = time.time()
                            st.rerun()
                    else:
                        st.markdown(
                            """
                            <div style='background:linear-gradient(135deg,#1E3A8A,#0D9488);
                                        border-radius:16px; padding:60px 20px; text-align:center;
                                        color:white; font-size:1.2rem;'>
                                🔴 LIVE — Video session in progress<br>
                                <span style='font-size:0.9rem; opacity:0.85;'>
                                    (Placeholder UI — connect a video SDK such as Twilio, Daily.co, or Zoom here)
                                </span>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                        elapsed = int(time.time() - st.session_state[start_key])
                        mins, secs = divmod(elapsed, 60)
                        st.metric("Session Timer", f"{mins:02d}:{secs:02d}")

                        cols = st.columns(3)
                        cols[0].button("🎤 Mute", key=f"mute_{appt.id}")
                        cols[1].button("📷 Camera Off", key=f"cam_{appt.id}")
                        if cols[2].button("📞 End Call", key=f"end_{appt.id}"):
                            st.session_state[session_key] = False
                            if appt.status != "completed":
                                appt.status = "completed"
                                db.commit()
                            st.success("Call ended. Session marked as completed.")
                            st.rerun()

                        st.button("🔄 Refresh timer", key=f"refresh_{appt.id}")

    finally:
        db.close()
