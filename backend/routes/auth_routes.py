"""Authentication routes: /register and /login."""

from flask import Blueprint

from auth.authentication import login as auth_login
from auth.authentication import register
from auth.google_oauth import google_callback, google_login, google_session

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["POST"])
def register_route():
    return register()


@auth_bp.route("/login", methods=["POST"])
def login_route():
    return auth_login()


@auth_bp.route("/auth/google/login")
def google_login_route():
    return google_login()


@auth_bp.route("/auth/google/callback")
def google_callback_route():
    return google_callback()


@auth_bp.route("/auth/google/session", methods=["POST"])
def google_session_route():
    return google_session()
