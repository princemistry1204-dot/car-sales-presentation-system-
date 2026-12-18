"""Authentication handlers: user registration and login.

Passwords are stored as SHA-256 hex digests, matching the hashing used by
the seeded admin/buyer accounts in ``database/schema.py``.
"""

import hashlib
import sqlite3

from flask import jsonify, request

from database.db_connection import connect


def _hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def register():
    data = request.get_json()

    username = data.get("username")
    email = data.get("email")
    password = data.get("password")
    role = data.get("role", "user")
    full_name = (data.get("name") or "").strip()

    if not email or not password:
        return jsonify({
            "success": False,
            "message": "Email and password are required."
        }), 400

    name_parts = full_name.split(None, 1)
    first_name = name_parts[0] if name_parts else ""
    last_name = name_parts[1] if len(name_parts) > 1 else ""

    # Username is optional — derive a unique one from the email when omitted.
    if not username:
        conn, cursor = connect()
        base = email.split("@")[0] or "user"
        base = "".join(c for c in base.lower() if c.isalnum() or c in "._-") or "user"
        candidate, counter = base[:40], 1
        while True:
            cursor.execute("SELECT 1 FROM users WHERE username = ?", (candidate,))
            if not cursor.fetchone():
                username = candidate
                break
            counter += 1
            candidate = f"{base[:36]}{counter}"
        conn.close()

    hashed_password = _hash_password(password)

    try:
        conn, cursor = connect()

        cursor.execute("""
            INSERT INTO users
            (username, email, password, role, first_name, last_name)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            username,
            email,
            hashed_password,
            role,
            first_name,
            last_name
        ))

        # Also auto-create a Customer profile for buyers so their purchases are linked
        if role == "user":
            cursor.execute("""
                INSERT INTO customer
                (User_ID, Name, Phone, Email, Driving_License)
                VALUES (?, ?, ?, ?, ?)
            """, (
                cursor.lastrowid,
                full_name or username,
                "",
                email,
                ""
            ))

        conn.commit()
        conn.close()

        return jsonify({
            "success": True,
            "message": "Registration successful!"
        })

    except sqlite3.IntegrityError:
        return jsonify({
            "success": False,
            "message": "Username or email already exists."
        }), 409


def login():
    data = request.get_json()

    # Accepts "email" (preferred) or "username" for backwards compatibility.
    identifier = (data.get("email") or data.get("username") or "").strip()
    password = data.get("password")
    expected_role = data.get("role")  # 'admin' or 'user'

    if not identifier or not password:
        return jsonify({
            "success": False,
            "message": "Email and password are required."
        }), 400

    hashed_password = _hash_password(password)

    conn, cursor = connect()

    cursor.execute("""
        SELECT id, username, email, role, first_name, last_name, google_id
        FROM users
        WHERE (LOWER(email) = LOWER(?) OR username = ?)
        AND password = ?
    """, (
        identifier,
        identifier,
        hashed_password
    ))

    user = cursor.fetchone()
    conn.close()

    if user:
        user_role = user[3] if len(user) > 3 and user[3] else "user"
        first_name = user[4] if len(user) > 4 else None
        last_name = user[5] if len(user) > 5 else None
        display_name = " ".join(p for p in (first_name, last_name) if p).strip() or user[1]

        if expected_role and expected_role.lower() == "admin" and user_role.lower() != "admin":
            return jsonify({
                "success": False,
                "message": "Access Denied: This account does not have Administrator privileges."
            }), 403

        return jsonify({
            "success": True,
            "message": "Login successful!",
            "user": {
                "id": user[0],
                "username": user[1],
                "email": user[2],
                "role": user_role,
                "first_name": first_name,
                "last_name": last_name,
                "name": display_name,
                "google_linked": bool(user[6]) if len(user) > 6 else False
            }
        })

    return jsonify({
        "success": False,
        "message": "Invalid email or password."
    }), 401
