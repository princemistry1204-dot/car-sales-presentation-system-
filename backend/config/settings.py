"""Application configuration.

Values that may differ between environments can be overridden through
environment variables (see .env.example).
"""

import os
from pathlib import Path

from dotenv import load_dotenv

# Project root: parent of the backend/ package directory.
PROJECT_ROOT = Path(__file__).resolve().parents[2]

load_dotenv(PROJECT_ROOT / ".env")

# Flask
FLASK_HOST = os.getenv("FLASK_HOST", "127.0.0.1")
FLASK_PORT = int(os.getenv("FLASK_PORT", "5000"))
FLASK_DEBUG = os.getenv("FLASK_DEBUG", "true").lower() in ("1", "true", "yes")

# Streamlit frontend
STREAMLIT_PORT = int(os.getenv("STREAMLIT_PORT", "8501"))
STREAMLIT_URL = os.getenv("STREAMLIT_URL", f"http://localhost:{STREAMLIT_PORT}")

# Public base URL of this Flask API — used to build the Google OAuth
# redirect_uri. Must match an authorized redirect URI in Google Cloud Console.
API_PUBLIC_URL = os.getenv("API_BASE_URL", f"http://127.0.0.1:{FLASK_PORT}")

# Google Sign-In (OAuth 2.0). Create credentials at
# https://console.cloud.google.com/apis/credentials (type: Web application)
# with redirect URI: {API_PUBLIC_URL}/auth/google/callback
GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID", "")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET", "")

# Uploaded listing images (served by the Flask backend at /uploads/<file>)
UPLOAD_FOLDER = PROJECT_ROOT / "uploads"
UPLOAD_FOLDER.mkdir(exist_ok=True)
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "gif"}
MAX_IMAGE_BYTES = 5 * 1024 * 1024  # 5 MB per image
MAX_IMAGES_PER_LISTING = 8
