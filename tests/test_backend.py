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


def test_register_requires_fields():
    resp = client().post("/register", json={})
    assert resp.status_code == 400


def test_marketplace_stats():
    resp = client().get("/marketplace_stats")
    assert resp.status_code == 200
