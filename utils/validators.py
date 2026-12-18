"""Input validation helpers for the frontend forms."""

import re

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_email(email: str):
    """Return an error message if *email* is invalid, else None."""
    if not email or "@" not in email or "." not in email or not _EMAIL_RE.match(email.strip()):
        return "Please enter a valid email address."
    return None


def validate_password(password: str, confirm_password: str = None, min_length: int = 6):
    """Return an error message if the password is invalid, else None."""
    if not password:
        return "Password is required."
    if confirm_password is not None and password != confirm_password:
        return "Passwords do not match."
    if len(password) < min_length:
        return f"Password must contain at least {min_length} characters."
    return None
