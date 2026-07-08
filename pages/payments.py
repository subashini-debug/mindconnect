"""
pages/payments.py
--------------------
Payment UI, invoice display, and payment history for patients. This
implements the UI/flow for a payment; it does not process real card data
(no PCI-scope handling) — in production this would call out to a payment
processor's hosted checkout (Stripe, Razorpay, etc.) rather than collecting
raw card numbers directly.
"""

from datetime import datetime

import streamlit as st

from database.database import get_db
from database.models import Payment, Appointment, Psychologist, User
from utils.helpers import format_currency, generate_transaction_ref, create_notification
from authentication.auth import require_role


def render_payments():
    require_role("patient")
    st.markdown("## 💳 Payments")

    db = get_db()
    try:
        my_id = st.session_state.user_id

        pending_payments = (
            db.query(Payment)
            .join(Appointment, Payment.appointment_id == Appointment.id)
            .filter(Appointment.patient_id == my_id, Payment.status == "pending")
            .all()
        )

        tabs = st.tabs(["Pending Payments", "Payment History"])

        with tabs[0]:
            if not pending_payments:
                st.success("You have no pending payments.")
            for pay in pending_payments:
                appt = db.query(Appointment).get(pay.appointment_id)
                psych = db.query(Psychologist).get(appt.psychologist_id)
                psych_user = db.query(User).get(psych.user_id) if psych else None

                with st.container(border=True):
                    st.markdown(f"**Session with {psych_user.full_name if psych_user else 'Unknown'}** "
                                f"on {appt.appointment_date} at {appt.appointment_time}")
                    st.markdown(f"Amount due: **{format_currency(pay.amount)}**")

                    with st.form(f"pay_form_{pay.id}"):
                        method = st.selectbox("Payment Method", ["Credit/Debit Card", "UPI", "PayPal"],
                                               key=f"method_{pay.id}")
                        if method == "Credit/Debit Card":
                            c1, c2 = st.columns(2)
                            c1.text_input("Card Number", placeholder="•••• •••• •••• ••••", key=f"card_{pay.id}")
                            c2.text_input("Expiry (MM/YY)", placeholder="MM/YY", key=f"exp_{pay.id}")
                            st.text_input("CVV", type="password", max_chars=4, key=f"cvv_{pay.id}")
                        elif method == "UPI":
                            st.text_input("UPI ID", placeholder="yourname@bank", key=f"upi_{pay.id}")
                        else:
                            st.caption("You will be redirected to PayPal to complete payment.")

                        confirm = st.form_submit_button("Pay Now", type="primary")

                    if confirm:
                        pay.status = "paid"
                        pay.payment_method = method.lower().split("/")[0].replace(" ", "_")
                        pay.transaction_ref = generate_transaction_ref()
                        create_notification(
                            db, my_id, "Payment Successful",
                            f"Your payment of {format_currency(pay.amount)} was processed successfully.",
                            category="payment",
                        )
                        db.commit()
                        st.success(f"Payment successful! Transaction ref: {pay.transaction_ref}")
                        st.rerun()

        with tabs[1]:
            history = (
                db.query(Payment)
                .join(Appointment, Payment.appointment_id == Appointment.id)
                .filter(Appointment.patient_id == my_id)
                .order_by(Payment.created_at.desc())
                .all()
            )
            if not history:
                st.caption("No payment history yet.")
            for pay in history:
                appt = db.query(Appointment).get(pay.appointment_id)
                psych = db.query(Psychologist).get(appt.psychologist_id) if appt else None
                psych_user = db.query(User).get(psych.user_id) if psych else None

                with st.container(border=True):
                    c1, c2, c3 = st.columns([3, 2, 2])
                    c1.markdown(f"**{psych_user.full_name if psych_user else 'Unknown'}**  \n"
                                f"Invoice: {pay.invoice_number or '-'}")
                    c2.markdown(f"{format_currency(pay.amount)}  \n`{pay.status.upper()}`")
                    if c3.button("View Invoice", key=f"invoice_{pay.id}"):
                        st.session_state[f"show_invoice_{pay.id}"] = True

                    if st.session_state.get(f"show_invoice_{pay.id}"):
                        st.markdown("---")
                        st.markdown(f"""
                        **MindConnect — Invoice**

                        - Invoice #: {pay.invoice_number or '-'}
                        - Transaction Ref: {pay.transaction_ref or '-'}
                        - Date: {pay.created_at.strftime('%Y-%m-%d') if pay.created_at else '-'}
                        - Service: Therapy session with {psych_user.full_name if psych_user else '-'}
                        - Amount: {format_currency(pay.amount, pay.currency)}
                        - Status: {pay.status.upper()}
                        """)

    finally:
        db.close()
