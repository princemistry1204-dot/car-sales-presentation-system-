"""Database connectivity and schema tests."""

from database.db_connection import DB_PATH, connect


def test_db_file_exists():
    assert DB_PATH.exists(), f"Database not found at {DB_PATH}"


def test_connect_returns_connection_and_cursor():
    conn, cur = connect()
    try:
        cur.execute("SELECT 1")
        assert cur.fetchone()[0] == 1
    finally:
        conn.close()


def test_core_tables_exist():
    conn, cur = connect()
    try:
        cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = {row[0] for row in cur.fetchall()}
    finally:
        conn.close()

    expected = {"cars", "customer", "employees", "booking", "payment", "users"}
    assert expected.issubset(tables)


def test_marketplace_tables_exist():
    conn, cur = connect()
    try:
        cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = {row[0] for row in cur.fetchall()}
    finally:
        conn.close()

    expected = {"vehicle_listings", "listing_images", "buyer_enquiries", "notifications"}
    assert expected.issubset(tables)
