"""
dashboards/admin_dashboard.py
--------------------------------
Administrative control panel: user management, psychologist approval,
appointment monitoring, revenue analytics, platform statistics, and
feedback/reports management.
"""

from datetime import datetime, timedelta

import pandas as pd
import streamlit as st

from database.database import get_db
from database.models import User, Psychologist, Appointment, Payment, Review
from utils.helpers import format_currency
from analytics.analytics import (
    revenue_trend_chart, daily_appointments_chart, monthly_appointments_chart,
    active_users_chart, most_booked_psychologists_chart, popular_specialties_chart,
    gender_distribution_chart, age_distribution_chart, ratings_distribution_chart,
)


def render_admin_dashboard():
    st.markdown("## 🛠️ Admin Control Panel")

    db = get_db()
    try:
        total_users = db.query(User).filter(User.role == "patient").count()
        total_psych = db.query(Psychologist).count()
        pending_approval = db.query(Psychologist).filter(Psychologist.is_approved == False).count()  # noqa: E712
        total_appts = db.query(Appointment).count()
        total_revenue = sum(p.amount for p in db.query(Payment).filter(Payment.status == "paid").all())

        c1, c2, c3, c4, c5 = st.columns(5)
        c1.metric("Patients", total_users)
        c2.metric("Psychologists", total_psych)
        c3.metric("Pending Approvals", pending_approval)
        c4.metric("Total Appointments", total_appts)
        c5.metric("Total Revenue", format_currency(total_revenue))

        st.divider()
        tabs = st.tabs([
            "✅ Psychologist Approvals", "👥 User Management", "📅 Appointments",
            "💬 Reviews & Feedback", "📊 Platform Analytics", "📄 Reports"
        ])

        # ---------------- Approvals ----------------
        with tabs[0]:
            st.markdown("#### Pending Psychologist Approvals")
            pending = db.query(Psychologist).filter(Psychologist.is_approved == False).all()  # noqa: E712
            if not pending:
                st.success("No pending approvals. All caught up!")
            for p in pending:
                user = db.query(User).get(p.user_id)
                with st.container(border=True):
                    cols = st.columns([3, 2, 2])
                    cols[0].markdown(f"**{user.full_name}**  \n{p.specialty}")
                    cols[1].markdown(f"{p.years_experience} yrs experience  \n{p.qualifications or '-'}")
                    approve = cols[2].button("Approve", key=f"approve_{p.id}")
                    reject = cols[2].button("Reject & Remove", key=f"reject_{p.id}")
                    if approve:
                        p.is_approved = True
                        db.commit()
                        st.rerun()
                    if reject:
                        db.delete(p)
                        db.delete(user)
                        db.commit()
                        st.rerun()

        # ---------------- User Management ----------------
        with tabs[1]:
            st.markdown("#### All Users")
            role_filter = st.selectbox("Filter by role", ["All", "patient", "psychologist", "admin"])
            query = db.query(User)
            if role_filter != "All":
                query = query.filter(User.role == role_filter)
            users = query.all()

            data = [{
                "ID": u.id, "Name": u.full_name, "Email": u.email, "Role": u.role,
                "Active": u.is_active, "Joined": u.created_at.strftime("%Y-%m-%d") if u.created_at else "-"
            } for u in users]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

            st.markdown("##### Deactivate / Reactivate a User")
            user_ids = {f"{u.full_name} ({u.email})": u.id for u in users}
            if user_ids:
                selected = st.selectbox("Select user", list(user_ids.keys()))
                colA, colB = st.columns(2)
                if colA.button("Toggle Active Status"):
                    u = db.query(User).get(user_ids[selected])
                    u.is_active = not u.is_active
                    db.commit()
                    st.rerun()

        # ---------------- Appointments ----------------
        with tabs[2]:
            st.markdown("#### All Appointments")
            appts = db.query(Appointment).order_by(Appointment.appointment_date.desc()).all()
            data = []
            for a in appts:
                patient = db.query(User).get(a.patient_id)
                psych = db.query(Psychologist).get(a.psychologist_id)
                psych_user = db.query(User).get(psych.user_id) if psych else None
                data.append({
                    "ID": a.id, "Patient": patient.full_name if patient else "-",
                    "Psychologist": psych_user.full_name if psych_user else "-",
                    "Date": a.appointment_date, "Time": a.appointment_time,
                    "Status": a.status, "Type": a.session_type,
                })
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

        # ---------------- Reviews & Feedback ----------------
        with tabs[3]:
            st.markdown("#### All Reviews")
            reviews = db.query(Review).order_by(Review.created_at.desc()).all()
            for r in reviews:
                patient = db.query(User).get(r.patient_id)
                psych = db.query(Psychologist).get(r.psychologist_id)
                psych_user = db.query(User).get(psych.user_id) if psych else None
                with st.container(border=True):
                    st.markdown(f"**{'⭐' * r.rating}** — {patient.full_name if patient else 'Unknown'} "
                                f"→ {psych_user.full_name if psych_user else 'Unknown'}")
                    if r.comment:
                        st.caption(r.comment)

        # ---------------- Analytics ----------------
        with tabs[4]:
            st.markdown("#### Platform-Wide Analytics")

            # Revenue trend
            payments = db.query(Payment).filter(Payment.status == "paid").all()
            rev_by_date = {}
            for p in payments:
                appt = db.query(Appointment).get(p.appointment_id)
                if appt:
                    rev_by_date.setdefault(appt.appointment_date, 0)
                    rev_by_date[appt.appointment_date] += p.amount
            rev_df = pd.DataFrame(sorted(rev_by_date.items()), columns=["date", "revenue"]) if rev_by_date else pd.DataFrame(columns=["date", "revenue"])
            st.plotly_chart(revenue_trend_chart(rev_df), use_container_width=True)

            col1, col2 = st.columns(2)
            with col1:
                appt_by_date = {}
                for a in appts:
                    appt_by_date.setdefault(a.appointment_date, 0)
                    appt_by_date[a.appointment_date] += 1
                daily_df = pd.DataFrame(sorted(appt_by_date.items()), columns=["date", "count"]) if appt_by_date else pd.DataFrame(columns=["date", "count"])
                st.plotly_chart(daily_appointments_chart(daily_df), use_container_width=True)

            with col2:
                month_counts = {}
                for a in appts:
                    month = a.appointment_date[:7]
                    month_counts.setdefault(month, 0)
                    month_counts[month] += 1
                month_df = pd.DataFrame(sorted(month_counts.items()), columns=["month", "count"]) if month_counts else pd.DataFrame(columns=["month", "count"])
                st.plotly_chart(monthly_appointments_chart(month_df), use_container_width=True)

            col3, col4 = st.columns(2)
            with col3:
                booking_counts = {}
                for a in appts:
                    psych = db.query(Psychologist).get(a.psychologist_id)
                    if psych:
                        psych_user = db.query(User).get(psych.user_id)
                        name = psych_user.full_name if psych_user else f"Psych #{psych.id}"
                        booking_counts[name] = booking_counts.get(name, 0) + 1
                booked_df = pd.DataFrame(list(booking_counts.items()), columns=["name", "bookings"]) if booking_counts else pd.DataFrame(columns=["name", "bookings"])
                st.plotly_chart(most_booked_psychologists_chart(booked_df), use_container_width=True)

            with col4:
                specialty_counts = {}
                for p in db.query(Psychologist).all():
                    specialty_counts[p.specialty] = specialty_counts.get(p.specialty, 0) + 1
                spec_df = pd.DataFrame(list(specialty_counts.items()), columns=["specialty", "count"]) if specialty_counts else pd.DataFrame(columns=["specialty", "count"])
                st.plotly_chart(popular_specialties_chart(spec_df), use_container_width=True)

            col5, col6 = st.columns(2)
            with col5:
                gender_counts = {}
                for u in db.query(User).filter(User.role == "patient").all():
                    g = u.gender or "Unspecified"
                    gender_counts[g] = gender_counts.get(g, 0) + 1
                gender_df = pd.DataFrame(list(gender_counts.items()), columns=["gender", "count"]) if gender_counts else pd.DataFrame(columns=["gender", "count"])
                st.plotly_chart(gender_distribution_chart(gender_df), use_container_width=True)

            with col6:
                all_reviews = db.query(Review).all()
                rating_counts = {}
                for r in all_reviews:
                    rating_counts[r.rating] = rating_counts.get(r.rating, 0) + 1
                rating_df = pd.DataFrame(list(rating_counts.items()), columns=["rating", "count"]) if rating_counts else pd.DataFrame(columns=["rating", "count"])
                st.plotly_chart(ratings_distribution_chart(rating_df), use_container_width=True)

        # ---------------- Reports ----------------
        with tabs[5]:
            st.markdown("#### Generate Report")
            st.caption("Download a CSV snapshot of platform activity.")
            appts_df = pd.DataFrame(data) if 'data' in dir() else pd.DataFrame()
            if appts_df.empty and appts:
                appts_df = pd.DataFrame([{
                    "ID": a.id, "Date": a.appointment_date, "Status": a.status
                } for a in appts])
            csv = appts_df.to_csv(index=False).encode("utf-8")
            st.download_button("Download Appointments CSV", data=csv,
                                file_name=f"mindconnect_appointments_{datetime.utcnow().date()}.csv",
                                mime="text/csv")

    finally:
        db.close()
