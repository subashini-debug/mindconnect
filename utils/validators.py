"""
utils/validators.py
---------------------
Reusable input validation helpers used across the app to keep data clean
and to provide a first line of defense against malformed or malicious input.
"""

import re

EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")


def is_valid_email(email: str) -> bool:
    """Basic RFC-5322-lite email format validation."""
    if not email:
        return False
    return bool(EMAIL_REGEX.match(email.strip()))


def is_strong_password(password: str) -> bool:
    """Require at least 8 characters, with at least one letter and one digit."""
    if not password or len(password) < 8:
        return False
    has_letter = any(c.isalpha() for c in password)
    has_digit = any(c.isdigit() for c in password)
    return has_letter and has_digit


def is_valid_phone(phone: str) -> bool:
    """Accepts digits, spaces, +, -, ( ) — 7 to 15 digits total."""
    if not phone:
        return True  # phone is optional in most forms
    digits = re.sub(r"[^\d]", "", phone)
    return 7 <= len(digits) <= 15


def sanitize_text(text: str, max_length: int = 2000) -> str:
    """Strip whitespace and enforce a maximum length to guard against
    excessively large inputs (defense in depth alongside parameterized
    queries, which SQLAlchemy already provides against SQL injection)."""
    if text is None:
        return ""
    cleaned = text.strip()
    return cleaned[:max_length]


def is_valid_rating(rating) -> bool:
    try:
        r = int(rating)
        return 1 <= r <= 5
    except (ValueError, TypeError):
        return False


def is_valid_future_date(date_str: str) -> bool:
    """Check a YYYY-MM-DD string represents today or a future date."""
    from datetime import datetime
    try:
        d = datetime.strptime(date_str, "%Y-%m-%d").date()
        return d >= datetime.utcnow().date()
    except ValueError:
        return False
