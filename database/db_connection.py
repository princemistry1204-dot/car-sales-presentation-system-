"""Central database connectivity for the Car Sales Prediction System.

All modules should obtain connections through :func:`connect` (or
:func:`get_connection`) so the database location is defined in exactly one
place.
"""

import sqlite3
from pathlib import Path

# database/cars.db — resolved relative to this file, never the CWD.
DB_PATH = Path(__file__).resolve().parent / "cars.db"


def connect():
    """Return ``(connection, cursor)`` for the application database."""
    conn = sqlite3.connect(str(DB_PATH))
    return conn, conn.cursor()


def get_connection():
    """Return a bare sqlite3 connection (Flask-style helper)."""
    return sqlite3.connect(str(DB_PATH))
