"""Google Sign-In (OAuth 2.0) handlers.

Flow:
  1. ``GET /auth/google/login`` redirects the browser to Google's consent
     screen.
  2. ``GET /auth/google/callback`` exchanges the authorization code for an
     ID token, verifies it, finds-or-creates the user, stores a short-lived
     one-time ticket, and redirects back to the Streamlit app.
  3. ``POST /auth/google/session`` lets the Streamlit frontend redeem that
     ticket for the user profile.
"""

import hashlib
import secrets
import sqlite3
import time
from urllib.parse import urlencode

import requests
from flask import jsonify, redirect, request
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token as google_id_token

from backend.config import settings
from database.db_connection import connect

GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_SCOPES = "openid email profile"

# state -> creation timestamp (CSRF protection for the OAuth handshake)
_OAUTH_STATES = {}
# ticket -> (creation timestamp, user dict); single-use, short-lived
_TICKETS = {}
_STATE_TTL = 600          # seconds
_TICKET_TTL = 120         # seconds


def _purge(store, ttl):
    now = time.time()
    for key in [k for k, (ts, _) in store.items() if now - ts > ttl]:
        store.pop(key, None)


def _google_configured() -> bool:
    return bool(settings.GOOGLE_CLIENT_ID and settings.GOOGLE_CLIENT_SECRET)


def _redirect_uri() -> str:
    return f"{settings.API_PUBLIC_URL}/auth/google/callback"


def _streamlit_url(path: str = "/") -> str:
    return f"{settings.STREAMLIT_URL.rstrip('/')}{path}"


def google_login():
    """Step 1: send the browser to Google's authorization page."""
    if not _google_configured():
        return jsonify({
            "success": False,
            "message": "Google Sign-In is not configured. Set GOOGLE_CLIENT_ID "
                       "and GOOGLE_CLIENT_SECRET."
        }), 503

    _purge(_OAUTH_STATES, _STATE_TTL)
    state = secrets.token_urlsafe(16)
    _OAUTH_STATES[state] = (time.time(), None)

    params = {
        "client_id": settings.GOOGLE_CLIENT_ID,
        "redirect_uri": _redirect_uri(),
        "response_type": "code",
        "scope": GOOGLE_SCOPES,
        "state": state,
        "access_type": "online",
        "prompt": "select_account",
    }
    return redirect(f"{GOOGLE_AUTH_URL}?{urlencode(params)}")


def _unique_username(cursor, base: str) -> str:
    """Derive a unique username from an email local-part or display name."""
    base = "".join(c for c in (base or "").strip().lower()
                   if c.isalnum() or c in "._-") or "user"
    candidate = base[:40]
    counter = 1
    while True:
        cursor.execute("SELECT 1 FROM users WHERE username = ?", (candidate,))
        if not cursor.fetchone():
            return candidate
        counter += 1
        candidate = f"{base[:36]}{counter}"


_USER_COLS = "id, username, email, role, first_name, last_name, google_id"


def _display_name(first_name, last_name, username) -> str:
    name = " ".join(p for p in (first_name, last_name) if p).strip()
    return name or username


def _row_to_user(row):
    """Convert a users-table row to the API user payload."""
    first_name, last_name = row[4], row[5]
    return {
        "id": row[0],
        "username": row[1],
        "email": row[2],
        "role": row[3] or "user",
        "first_name": first_name,
        "last_name": last_name,
        "name": _display_name(first_name, last_name, row[1]),
        "google_linked": bool(row[6]),
    }


def _find_or_create_user(email: str, google_sub: str,
                         first_name: str, last_name: str):
    """Return the users-table row for a verified Google identity.

    Resolution order prevents duplicates and links accounts securely:
      1. A user already linked to this Google ``sub`` -> log them in.
      2. An existing account with the same verified email -> link the
         Google identity to it (no duplicate account, no data loss).
      3. Otherwise -> create a new passwordless user + customer profile.
    """
    conn, cursor = connect()

    user = None
    if google_sub:
        cursor.execute(
            f"SELECT {_USER_COLS} FROM users WHERE google_id = ?",
            (google_sub,))
        user = cursor.fetchone()

    if not user:
        cursor.execute(
            f"SELECT {_USER_COLS} FROM users WHERE LOWER(email) = LOWER(?)",
            (email,))
        user = cursor.fetchone()
        if user:
            # Verified-email match: attach the Google identity to the
            # existing account instead of creating a duplicate.
            cursor.execute("""
                UPDATE users
                SET google_id = ?,
                    first_name = COALESCE(NULLIF(?, ''), first_name),
                    last_name = COALESCE(NULLIF(?, ''), last_name)
                WHERE id = ?
            """, (google_sub or None, first_name, last_name, user[0]))
            conn.commit()
            cursor.execute(
                f"SELECT {_USER_COLS} FROM users WHERE id = ?", (user[0],))
            user = cursor.fetchone()

    if not user:
        username = _unique_username(cursor, email.split("@")[0] or "user")
        # Random unusable password: Google accounts sign in via OAuth only.
        password_hash = hashlib.sha256(
            secrets.token_urlsafe(32).encode()).hexdigest()

        cursor.execute("""
            INSERT INTO users
            (username, email, password, role, google_id, first_name, last_name)
            VALUES (?, ?, ?, 'user', ?, ?, ?)
        """, (username, email, password_hash, google_sub or None,
              first_name, last_name))
        user_id = cursor.lastrowid

        # Auto-create the customer profile, matching register() behaviour.
        cursor.execute("""
            INSERT INTO customer (User_ID, Name, Phone, Email, Driving_License)
            VALUES (?, ?, ?, ?, ?)
        """, (user_id,
              _display_name(first_name, last_name, username),
              "", email, ""))

        conn.commit()
        cursor.execute(
            f"SELECT {_USER_COLS} FROM users WHERE id = ?", (user_id,))
        user = cursor.fetchone()

    conn.close()
    return user


def google_callback():
    """Step 2: handle Google's redirect back with ?code=&state=."""
    if not _google_configured():
        return redirect(_streamlit_url("/?google_error=config"))

    _purge(_OAUTH_STATES, _STATE_TTL)
    state = request.args.get("state", "")
    code = request.args.get("code", "")

    # Validate state (CSRF) — must exist and be unused.
    if not state or state not in _OAUTH_STATES or not code:
        return redirect(_streamlit_url("/?google_error=state"))
    _OAUTH_STATES.pop(state, None)

    # Exchange the authorization code for tokens.
    try:
        token_resp = requests.post(
            GOOGLE_TOKEN_URL,
            data={
                "code": code,
                "client_id": settings.GOOGLE_CLIENT_ID,
                "client_secret": settings.GOOGLE_CLIENT_SECRET,
                "redirect_uri": _redirect_uri(),
                "grant_type": "authorization_code",
            },
            timeout=15,
        )
        tokens = token_resp.json()
    except Exception:
        return redirect(_streamlit_url("/?google_error=exchange"))

    id_token = tokens.get("id_token")
    if not id_token:
        return redirect(_streamlit_url("/?google_error=exchange"))

    # Verify the ID token signature, audience and expiry.
    try:
        claims = google_id_token.verify_oauth2_token(
            id_token,
            google_requests.Request(),
            settings.GOOGLE_CLIENT_ID,
        )
    except Exception:
        return redirect(_streamlit_url("/?google_error=verify"))

    email = claims.get("email")
    if not email or not claims.get("email_verified", True):
        return redirect(_streamlit_url("/?google_error=email"))

    try:
        user_row = _find_or_create_user(
            email,
            claims.get("sub", ""),
            claims.get("given_name", "") or "",
            claims.get("family_name", "") or "",
        )
    except sqlite3.IntegrityError:
        return redirect(_streamlit_url("/?google_error=exists"))
    except Exception:
        return redirect(_streamlit_url("/?google_error=server"))

    _purge(_TICKETS, _TICKET_TTL)
    ticket = secrets.token_urlsafe(32)
    _TICKETS[ticket] = (time.time(), _row_to_user(user_row))

    return redirect(_streamlit_url(f"/?google_ticket={ticket}"))


def google_session():
    """Step 3: redeem a one-time ticket for the user profile."""
    data = request.get_json(silent=True) or {}
    ticket = data.get("ticket", "")

    if not ticket:
        return jsonify({"success": False, "message": "Ticket is required."}), 400

    _purge(_TICKETS, _TICKET_TTL)
    entry = _TICKETS.pop(ticket, None)

    if not entry:
        return jsonify({
            "success": False,
            "message": "Google sign-in session expired. Please try again."
        }), 401

    return jsonify({"success": True, "user": entry[1]})
