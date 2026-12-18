"""Shared helper functions used across the application."""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

# Base URL of the Flask REST API. Override with the API_BASE_URL env var
# (e.g. when the frontend and backend run on different hosts).
API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:5000")


def inr(value) -> str:
    """Format a number as an Indian-Rupee string (e.g. ₹1,23,456)."""
    try:
        return f"₹{float(value):,.0f}"
    except Exception:
        return "₹0"
