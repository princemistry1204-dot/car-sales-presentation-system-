"""Backend API tests using the Flask test client."""

from backend.controller import app


def client():
    app.config["TESTING"] = True
    return app.test_client()


def test_get_cars_returns_list():
    resp = client().get("/get_cars")
    assert resp.status_code == 200
    assert isinstance(resp.get_json(), list)


def test_total_vehicles():
    resp = client().get("/total_vehicles")
    assert resp.status_code == 200
    assert "total_vehicles" in resp.get_json()


def test_showroom_metrics():
    resp = client().get("/get_showroom_metrics")
    assert resp.status_code == 200
    data = resp.get_json()
    for key in ("total_cars", "available_cars", "sold_cars", "total_bookings", "total_revenue"):
        assert key in data


def test_admin_login_success():
    resp = client().post("/login", json={
        "username": "admin",
        "password": "admin123",
        "role": "admin",
    })
    assert resp.status_code == 200
    assert resp.get_json()["success"] is True


def test_login_rejects_bad_password():
    resp = client().post("/login", json={
        "username": "admin",
        "password": "wrong",
        "role": "admin",
    })
    assert resp.status_code == 401


def test_admin_login_with_email():
    resp = client().post("/login", json={
        "email": "admin@autodrive.com",
        "password": "admin123",
        "role": "admin",
    })
    assert resp.status_code == 200
    assert resp.get_json()["success"] is True


def test_google_session_requires_ticket():
    resp = client().post("/auth/google/session", json={})
    assert resp.status_code == 400


def test_google_session_rejects_bad_ticket():
    resp = client().post("/auth/google/session", json={"ticket": "not-a-real-ticket"})
    assert resp.status_code == 401


def test_register_with_name_and_login_returns_profile():
    email = "devin-test-register@example.com"
    # cleanup helper
    from database.db_connection import connect
    conn, cur = connect()
    cur.execute("SELECT id FROM users WHERE email = ?", (email,))
    row = cur.fetchone()
    if row:
        cur.execute("DELETE FROM customer WHERE User_ID = ?", (row[0],))
        cur.execute("DELETE FROM users WHERE id = ?", (row[0],))
        conn.commit()
    conn.close()

    resp = client().post("/register", json={
        "name": "Devin Test",
        "email": email,
        "password": "password123",
        "role": "user",
    })
    assert resp.status_code == 200
    assert resp.get_json()["success"] is True

    resp = client().post("/login", json={
        "email": email,
        "password": "password123",
        "role": "user",
    })
    assert resp.status_code == 200
    user = resp.get_json()["user"]
    assert user["name"] == "Devin Test"
    assert user["first_name"] == "Devin"
    assert user["last_name"] == "Test"
    assert user["google_linked"] is False

    # cleanup
    conn, cur = connect()
    cur.execute("SELECT id FROM users WHERE email = ?", (email,))
    row = cur.fetchone()
    if row:
        cur.execute("DELETE FROM customer WHERE User_ID = ?", (row[0],))
        cur.execute("DELETE FROM users WHERE id = ?", (row[0],))
        conn.commit()
    conn.close()


def test_register_requires_fields():
    resp = client().post("/register", json={})
    assert resp.status_code == 400


def test_marketplace_stats():
    resp = client().get("/marketplace_stats")
    assert resp.status_code == 200
