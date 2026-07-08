"""
pages/chat.py
--------------
Secure, timestamped messaging between a patient and their psychologist(s).
Each patient can only message psychologists they have an appointment history
with; each psychologist can only message their own patients.
"""

import streamlit as st

from database.database import get_db
from database.models import Appointment, Message, Psychologist, User
from utils.helpers import format_datetime
from utils.validators import sanitize_text
from authentication.auth import require_role


def _get_contacts(db, user_id, role):
    """Return a dict {display_name: other_user_id} of valid chat contacts,
    derived from appointment history (patients can only chat with
    psychologists they've booked, and vice versa)."""
    contacts = {}
    if role == "patient":
        appts = db.query(Appointment).filter(Appointment.patient_id == user_id).all()
        psych_ids = {a.psychologist_id for a in appts}
        for pid in psych_ids:
            psych = db.query(Psychologist).get(pid)
            if psych:
                user = db.query(User).get(psych.user_id)
                if user:
                    contacts[user.full_name] = user.id
    elif role == "psychologist":
        psych = db.query(Psychologist).filter(Psychologist.user_id == user_id).first()
        if psych:
            appts = db.query(Appointment).filter(Appointment.psychologist_id == psych.id).all()
            patient_ids = {a.patient_id for a in appts}
            for pid in patient_ids:
                user = db.query(User).get(pid)
                if user:
                    contacts[user.full_name] = user.id
    return contacts


def render_chat():
    require_role("patient", "psychologist")
    st.markdown("## 💬 Secure Messaging")

    db = get_db()
    try:
        role = st.session_state.user_role
        my_id = st.session_state.user_id
        contacts = _get_contacts(db, my_id, role)

        if not contacts:
            st.info("You have no chat contacts yet. Book (or complete) an appointment first to unlock messaging.")
            return

        selected_name = st.selectbox("Conversation with", list(contacts.keys()))
        other_id = contacts[selected_name]

        messages = (
            db.query(Message)
            .filter(
                ((Message.sender_id == my_id) & (Message.receiver_id == other_id)) |
                ((Message.sender_id == other_id) & (Message.receiver_id == my_id))
            )
            .order_by(Message.timestamp.asc())
            .all()
        )

        # Mark incoming as read
        for m in messages:
            if m.receiver_id == my_id and not m.is_read:
                m.is_read = True
        db.commit()

        chat_box = st.container(height=420, border=True)
        with chat_box:
            for m in messages:
                is_mine = m.sender_id == my_id
                align = "flex-end" if is_mine else "flex-start"
                bubble_color = "#2563EB" if is_mine else "#E2E8F0"
                text_color = "white" if is_mine else "#1E293B"
                st.markdown(
                    f"""
                    <div style='display:flex; justify-content:{align}; margin:4px 0;'>
                        <div style='background:{bubble_color}; color:{text_color}; padding:8px 14px;
                                    border-radius:14px; max-width:70%;'>
                            {m.content}
                            <div style='font-size:0.7em; opacity:0.75; margin-top:2px;'>
                                {format_datetime(m.timestamp)}
                            </div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        with st.form("send_message_form", clear_on_submit=True):
            new_message = st.text_input("Type your message", label_visibility="collapsed",
                                         placeholder="Type a message...")
            sent = st.form_submit_button("Send")

        if sent and new_message.strip():
            clean = sanitize_text(new_message, max_length=2000)
            db.add(Message(sender_id=my_id, receiver_id=other_id, content=clean))
            db.commit()
            st.rerun()

    finally:
        db.close()
