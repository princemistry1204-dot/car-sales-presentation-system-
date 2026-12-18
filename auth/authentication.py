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

    if not username or not email or not password:
        return jsonify({
            "success": False,
            "message": "All fields are required."
        }), 400

    hashed_password = _hash_password(password)

    try:
        conn, cursor = connect()

        cursor.execute("""
            INSERT INTO users
            (username, email, password, role)
            VALUES (?, ?, ?, ?)
        """, (
            username,
            email,
            hashed_password,
            role
        ))

        # Also auto-create a Customer profile for buyers so their purchases are linked
        if role == "user":
            cursor.execute("""
                INSERT INTO customer
                (User_ID, Name, Phone, Email, Driving_License)
                VALUES (?, ?, ?, ?, ?)
            """, (
                cursor.lastrowid,
                username,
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

    username = data.get("username")
    password = data.get("password")
    expected_role = data.get("role")  # 'admin' or 'user'

    if not username or not password:
        return jsonify({
            "success": False,
            "message": "Username and password are required."
        }), 400

    hashed_password = _hash_password(password)

    conn, cursor = connect()

    cursor.execute("""
        SELECT id, username, email, role
        FROM users
        WHERE username = ?
        AND password = ?
    """, (
        username,
        hashed_password
    ))

    user = cursor.fetchone()
    conn.close()

    if user:
        user_role = user[3] if len(user) > 3 and user[3] else "user"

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
                "role": user_role
            }
        })

    return jsonify({
        "success": False,
        "message": "Invalid username or password."
    }), 401
