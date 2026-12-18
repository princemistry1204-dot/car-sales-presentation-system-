"""Flask application entry point for the Car Sales Prediction System.

Run from the project root:

    python backend/controller.py
    # or
    python run.py
"""

import os
import sys
from pathlib import Path

# Ensure the project root is importable when this file is run directly.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from flask import Flask, redirect, send_from_directory

from backend.config import settings
from backend.routes import auth_routes, car_routes, prediction_routes
from database.schema import create_tables

app = Flask(__name__)

# Create/upgrade all tables (cars, users, marketplace, ...) on startup.
create_tables()

app.register_blueprint(auth_routes.auth_bp)
app.register_blueprint(car_routes.car_bp)
app.register_blueprint(prediction_routes.prediction_bp)


@app.route("/")
def index():
    # The API root has no page of its own — send browsers to the Streamlit app.
    return redirect(settings.STREAMLIT_URL)


# =========================================================
# STATIC: LISTING IMAGES
# =========================================================

@app.route("/uploads/<path:filename>")
def uploaded_file(filename):
    safe = os.path.basename(filename)
    return send_from_directory(str(settings.UPLOAD_FOLDER), safe)


if __name__ == "__main__":
    app.run(debug=settings.FLASK_DEBUG, host=settings.FLASK_HOST, port=settings.FLASK_PORT)
