"""Authentication routes: /register and /login."""

from flask import Blueprint

from auth.authentication import login as auth_login
from auth.authentication import register

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["POST"])
def register_route():
    return register()


@auth_bp.route("/login", methods=["POST"])
def login_route():
    return auth_login()
