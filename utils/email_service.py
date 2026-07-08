"""
utils/email_service.py
------------------------
Email notification service for MindConnect. Uses Python's built-in smtplib
so it works with any standard SMTP provider (SendGrid, Gmail SMTP, AWS SES
SMTP interface, etc.) by configuring the environment variables in .env.

If SMTP credentials are not configured, emails are logged instead of sent so
the rest of the app continues to function in a local/demo environment.
"""

import os
import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

logger = logging.getLogger("mindconnect.email")
logging.basicConfig(level=logging.INFO)

SMTP_HOST = os.getenv("SMTP_HOST", "")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
FROM_EMAIL = os.getenv("FROM_EMAIL", "no-reply@mindconnect.com")


def _smtp_configured() -> bool:
    return bool(SMTP_HOST and SMTP_USER and SMTP_PASSWORD)


def send_email(to_email: str, subject: str, body: str) -> bool:
    """Send a plain-text email. Returns True on (attempted) success.

    Falls back to logging the message if SMTP is not configured, which is
    the default for local development.
    """
    if not _smtp_configured():
        logger.info("[DEV MODE - email not sent] To: %s | Subject: %s\n%s",
                     to_email, subject, body)
        return True

    msg = MIMEMultipart()
    msg["From"] = FROM_EMAIL
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    try:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASSWORD)
            server.sendmail(FROM_EMAIL, to_email, msg.as_string())
        return True
    except Exception as exc:
        logger.error("Failed to send email to %s: %s", to_email, exc)
        return False


def send_appointment_confirmation(to_email: str, patient_name: str, psych_name: str,
                                   date: str, time: str) -> bool:
    subject = "Your MindConnect Appointment is Confirmed"
    body = (
        f"Hi {patient_name},\n\n"
        f"Your appointment with {psych_name} is confirmed for {date} at {time}.\n"
        f"You can join the session from the Video Consultation page a few minutes early.\n\n"
        f"Take care,\nThe MindConnect Team"
    )
    return send_email(to_email, subject, body)


def send_appointment_reminder(to_email: str, patient_name: str, psych_name: str,
                               date: str, time: str) -> bool:
    subject = "Reminder: Upcoming MindConnect Appointment"
    body = (
        f"Hi {patient_name},\n\n"
        f"This is a friendly reminder of your upcoming appointment with "
        f"{psych_name} on {date} at {time}.\n\n"
        f"See you soon,\nThe MindConnect Team"
    )
    return send_email(to_email, subject, body)
