"""The auth blueprint and the helpers its route modules share."""

from flask import Blueprint


bp = Blueprint("auth", __name__, url_prefix="/auth")
