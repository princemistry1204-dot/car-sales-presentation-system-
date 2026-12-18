"""Tests for Google Sign-In account resolution and profile storage."""

from auth.google_oauth import _find_or_create_user, _row_to_user
from database.db_connection import connect

TEST_EMAIL = "devin-test-google@example.com"
TEST_SUB = "google-sub-12345"


def _cleanup(email=TEST_EMAIL):
    conn, cur = connect()
    cur.execute("SELECT id FROM users WHERE email = ?", (email,))
    row = cur.fetchone()
    if row:
        cur.execute("DELETE FROM customer WHERE User_ID = ?", (row[0],))
        cur.execute("DELETE FROM users WHERE id = ?", (row[0],))
    conn.commit()
    conn.close()


def test_google_user_created_with_profile_fields():
    _cleanup()
    try:
        row = _find_or_create_user(TEST_EMAIL, TEST_SUB, "Devin", "Test")
        user = _row_to_user(row)

        assert user["email"] == TEST_EMAIL
        assert user["google_linked"] is True
        assert user["first_name"] == "Devin"
        assert user["last_name"] == "Test"
        assert user["name"] == "Devin Test"
        assert user["role"] == "user"

        # Customer profile auto-created and linked
        conn, cur = connect()
        cur.execute(
            "SELECT Name, Email FROM customer WHERE User_ID = ?", (user["id"],))
        customer = cur.fetchone()
        conn.close()
        assert customer is not None
        assert customer[1] == TEST_EMAIL
    finally:
        _cleanup()


def test_google_login_returns_same_account():
    _cleanup()
    try:
        first = _row_to_user(_find_or_create_user(
            TEST_EMAIL, TEST_SUB, "Devin", "Test"))
        second = _row_to_user(_find_or_create_user(
            TEST_EMAIL, TEST_SUB, "Devin", "Test"))
        assert first["id"] == second["id"]

        # Only one account exists for this email
        conn, cur = connect()
        cur.execute("SELECT COUNT(*) FROM users WHERE email = ?", (TEST_EMAIL,))
        assert cur.fetchone()[0] == 1
        conn.close()
    finally:
        _cleanup()


def test_google_links_existing_email_account():
    """A password account with the same verified email gets linked, not duplicated."""
    _cleanup()
    conn, cur = connect()
    import hashlib
    cur.execute("""
        INSERT INTO users (username, email, password, role)
        VALUES (?, ?, ?, 'user')
    """, ("existingbuyer", TEST_EMAIL,
          hashlib.sha256(b"secret123").hexdigest()))
    existing_id = cur.lastrowid
    conn.commit()
    conn.close()

    try:
        user = _row_to_user(_find_or_create_user(
            TEST_EMAIL, TEST_SUB, "Linked", "User"))
        assert user["id"] == existing_id
        assert user["username"] == "existingbuyer"   # original username kept
        assert user["google_linked"] is True
        assert user["first_name"] == "Linked"

        # Still exactly one account
        conn, cur = connect()
        cur.execute("SELECT COUNT(*) FROM users WHERE email = ?", (TEST_EMAIL,))
        assert cur.fetchone()[0] == 1
        conn.close()
    finally:
        _cleanup()
