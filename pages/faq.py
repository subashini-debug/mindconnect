"""
pages/faq.py
-------------
Static FAQ plus the Groq-powered AI Wellness Assistant chat interface.
"""

import streamlit as st

from ai.groq_assistant import ask_wellness_assistant

STATIC_FAQS = [
    ("How do I book an appointment?",
     "Go to the Psychologists page, filter to find someone who fits your needs, and click "
     "'View & Book'. You'll be able to choose a date, time, and session type."),
    ("Is my information private?",
     "Yes. Passwords are hashed with bcrypt, and messages between you and your psychologist "
     "are only visible to the two of you."),
    ("Can I cancel or reschedule?",
     "Yes, from the Appointments page under 'My Appointments' you can cancel or reschedule "
     "any pending or confirmed appointment."),
    ("What if I'm having a mental health emergency?",
     "MindConnect is not an emergency service. If you are in crisis, please contact your local "
     "emergency number or a crisis line immediately."),
    ("How does payment work?",
     "After booking, visit the Payments page to complete payment for your session. You can view "
     "invoices and payment history there as well."),
]


def render_faq():
    st.markdown("## ❓ FAQ & AI Wellness Assistant")

    tab1, tab2 = st.tabs(["Frequently Asked Questions", "🤖 AI Wellness Assistant"])

    with tab1:
        for question, answer in STATIC_FAQS:
            with st.expander(question):
                st.write(answer)

    with tab2:
        st.caption(
            "This assistant can answer general wellness questions, explain therapy types, "
            "suggest coping strategies, and help you prepare for sessions. It cannot diagnose, "
            "prescribe medication, or replace a licensed psychologist."
        )

        if "ai_chat_history" not in st.session_state:
            st.session_state.ai_chat_history = []

        for msg in st.session_state.ai_chat_history:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        user_input = st.chat_input("Ask about stress, coping strategies, therapy types...")
        if user_input:
            st.session_state.ai_chat_history.append({"role": "user", "content": user_input})
            with st.chat_message("user"):
                st.markdown(user_input)

            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    reply = ask_wellness_assistant(
                        user_input,
                        conversation_history=st.session_state.ai_chat_history[:-1],
                    )
                st.markdown(reply)

            st.session_state.ai_chat_history.append({"role": "assistant", "content": reply})

        st.markdown("---")
        st.caption(
            "⚠️ If you are experiencing thoughts of self-harm or suicide, please contact your "
            "local emergency number or a crisis line (e.g., 988 in the US) immediately, or reach "
            "out to someone you trust."
        )
