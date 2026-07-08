"""
utils/helpers.py
------------------
Miscellaneous helper functions shared across pages/dashboards: formatting,
invoice number generation, notification creation, and small UI helpers.
"""

import random
import string
from datetime import datetime

import streamlit as st

from database.models import Notification


def format_currency(amount: float, currency: str = "USD") -> str:
    symbols = {"USD": "$", "EUR": "€", "GBP": "£", "INR": "₹"}
    symbol = symbols.get(currency, currency + " ")
    return f"{symbol}{amount:,.2f}"


def format_datetime(dt: datetime) -> str:
    if dt is None:
        return "-"
    return dt.strftime("%b %d, %Y at %I:%M %p")


def generate_invoice_number() -> str:
    year = datetime.utcnow().year
    suffix = "".join(random.choices(string.digits, k=6))
    return f"INV-{year}-{suffix}"


def generate_transaction_ref() -> str:
    return "TXN" + "".join(random.choices(string.ascii_uppercase + string.digits, k=10))


def create_notification(db, user_id: int, title: str, message: str, category: str = "general"):
    """Insert a notification row for a user. Caller is responsible for
    committing the session."""
    note = Notification(user_id=user_id, title=title, message=message, category=category)
    db.add(note)
    return note


def star_rating_display(rating: float) -> str:
    """Render a numeric rating as a string of stars, e.g. 4.5 -> '★★★★☆'."""
    full_stars = int(round(rating))
    full_stars = max(0, min(5, full_stars))
    return "★" * full_stars + "☆" * (5 - full_stars)


def show_toast(message: str, kind: str = "success"):
    """Display a dismissible-feeling notification banner using native
    Streamlit components (success/error/warning/info)."""
    kind_map = {
        "success": st.success,
        "error": st.error,
        "warning": st.warning,
        "info": st.info,
    }
    fn = kind_map.get(kind, st.info)
    fn(message)


def initials_avatar(name: str) -> str:
    """Return the initials of a name for use as a text-based avatar."""
    if not name:
        return "?"
    parts = name.strip().split()
    if len(parts) == 1:
        return parts[0][0].upper()
    return (parts[0][0] + parts[-1][0]).upper()


def get_weekday_name(date_str: str) -> str:
    """Return the weekday name (e.g. 'Monday') for a YYYY-MM-DD date string."""
    try:
        d = datetime.strptime(date_str, "%Y-%m-%d")
        return d.strftime("%A")
    except ValueError:
        return ""
