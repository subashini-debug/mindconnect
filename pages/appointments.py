"""
pages/appointments.py
------------------------
Appointment booking, cancellation, rescheduling, and history for patients.
"""

import json
from datetime import datetime, date, timedelta

import streamlit as st

from database.database import get_db
from database.models import Appointment, Psychologist, User, Payment
from utils.helpers import format_currency, generate_invoice_number, create_notification
from utils.email_service import send_appointment_confirmation
from authentication.auth import require_role


def _available_slots(psych: Psychologist, chosen_date: date):
    try:
        schedule = json.loads(psych.availability_json) if psych.availability_json else {}
    except json.JSONDecodeError:
        schedule = {}
    weekday = chosen_date.strftime("%A")
    return schedule.get(weekday, [])


def render_appointments():
    require_role("patient")
    st.markdown("## 📅 Appointments")

    db = get_db()
    try:
        tabs = st.tabs(["Book New Appointment", "My Appointments"])

        # ---------------- Book ----------------
        with tabs[0]:
            approved = db.query(Psychologist).filter(Psychologist.is_approved == True).all()  # noqa: E712
            options = {}
            for p in approved:
                user = db.query(User).get(p.user_id)
                if user:
                    options[f"{user.full_name} — {p.specialty} ({format_currency(p.consultation_fee)})"] = p.id

            if not options:
                st.info("No approved psychologists available yet. Please check back soon.")
            else:
                preselect_id = st.session_state.get("selected_psychologist_id")
                default_index = 0
                if preselect_id:
                    for i, (_, pid) in enumerate(options.items()):
                        if pid == preselect_id:
                            default_index = i
                            break

                choice = st.selectbox("Choose a psychologist", list(options.keys()), index=default_index)
                psych_id = options[choice]
                psych = db.query(Psychologist).get(psych_id)

                col1, col2 = st.columns(2)
                chosen_date = col1.date_input("Select date", min_value=date.today(),
                                               max_value=date.today() + timedelta(days=60))
                slots = _available_slots(psych, chosen_date)
                if not slots:
                    col2.warning("No slots configured for this day. Try another date.")
                    chosen_time = None
                else:
                    chosen_time = col2.selectbox("Select time", slots)

                session_type = st.radio("Session type", ["video", "chat"], horizontal=True)
                reason = st.text_area("Reason for visit (optional, shared with your psychologist)",
                                       max_chars=500)

                if st.button("Confirm Booking", type="primary", disabled=(chosen_time is None)):
                    # Prevent double-booking of the same slot
                    clash = db.query(Appointment).filter(
                        Appointment.psychologist_id == psych_id,
                        Appointment.appointment_date == chosen_date.isoformat(),
                        Appointment.appointment_time == chosen_time,
                        Appointment.status.in_(["pending", "confirmed"]),
                    ).first()
                    if clash:
                        st.error("That slot was just booked by someone else. Please choose another.")
                    else:
                        appt = Appointment(
                            patient_id=st.session_state.user_id,
                            psychologist_id=psych_id,
                            appointment_date=chosen_date.isoformat(),
                            appointment_time=chosen_time,
                            session_type=session_type,
                            status="confirmed",
                            reason_for_visit=reason,
                        )
                        db.add(appt)
                        db.flush()

                        payment = Payment(
                            appointment_id=appt.id,
                            amount=psych.consultation_fee,
                            status="pending",
                            invoice_number=generate_invoice_number(),
                        )
                        db.add(payment)

                        psych_user = db.query(User).get(psych.user_id)
                        create_notification(
                            db, psych.user_id if False else psych_user.id,
                            "New Appointment Booked",
                            f"A new session was booked for {chosen_date.isoformat()} at {chosen_time}.",
                            category="appointment",
                        )
                        db.commit()

                        patient = db.query(User).get(st.session_state.user_id)
                        send_appointment_confirmation(
                            patient.email, patient.full_name, psych_user.full_name,
                            chosen_date.isoformat(), chosen_time
                        )

                        st.success("Appointment booked! Please complete payment on the Payments page.")
                        st.balloons()

        # ---------------- My Appointments ----------------
        with tabs[1]:
            appts = (
                db.query(Appointment)
                .filter(Appointment.patient_id == st.session_state.user_id)
                .order_by(Appointment.appointment_date.desc())
                .all()
            )
            if not appts:
                st.info("You haven't booked any appointments yet.")

            for appt in appts:
                psych = db.query(Psychologist).get(appt.psychologist_id)
                psych_user = db.query(User).get(psych.user_id) if psych else None
                with st.container(border=True):
                    c1, c2, c3 = st.columns([3, 2, 2])
                    c1.markdown(f"**{psych_user.full_name if psych_user else 'Unknown'}**  \n"
                                f"{psych.specialty if psych else ''}")
                    c2.markdown(f"🗓️ {appt.appointment_date}  \n🕐 {appt.appointment_time}")
                    c3.markdown(f"Status: `{appt.status.upper()}`")

                    if appt.status in ("pending", "confirmed"):
                        b1, b2, b3 = st.columns(3)
                        new_date = b1.date_input("Reschedule to", value=None,
                                                  min_value=date.today(),
                                                  key=f"resched_date_{appt.id}")
                        if b2.button("Reschedule", key=f"resched_btn_{appt.id}") and new_date:
                            appt.appointment_date = new_date.isoformat()
                            appt.status = "rescheduled"
                            db.commit()
                            st.success("Appointment rescheduled.")
                            st.rerun()
                        if b3.button("Cancel Appointment", key=f"cancel_{appt.id}"):
                            appt.status = "cancelled"
                            db.commit()
                            st.warning("Appointment cancelled.")
                            st.rerun()

    finally:
        db.close()
