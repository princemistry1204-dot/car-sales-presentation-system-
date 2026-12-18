"""Application configuration.

Values that may differ between environments can be overridden through
environment variables (see .env.example).
"""

import os
from pathlib import Path

# Project root: parent of the backend/ package directory.
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Flask
FLASK_HOST = os.getenv("FLASK_HOST", "127.0.0.1")
FLASK_PORT = int(os.getenv("FLASK_PORT", "5000"))
FLASK_DEBUG = os.getenv("FLASK_DEBUG", "true").lower() in ("1", "true", "yes")

# Streamlit frontend
STREAMLIT_PORT = int(os.getenv("STREAMLIT_PORT", "8501"))

# Uploaded listing images (served by the Flask backend at /uploads/<file>)
UPLOAD_FOLDER = PROJECT_ROOT / "uploads"
UPLOAD_FOLDER.mkdir(exist_ok=True)
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "gif"}
MAX_IMAGE_BYTES = 5 * 1024 * 1024  # 5 MB per image
MAX_IMAGES_PER_LISTING = 8
