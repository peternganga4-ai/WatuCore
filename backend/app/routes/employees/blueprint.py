"""The employees blueprint and the helpers its route modules share."""

from flask import Blueprint

from app.services import auth_service


bp = Blueprint("employees", __name__, url_prefix="")


def _principal():
    return auth_service.current_principal()
