"""The attendance blueprint and the helpers its route modules share."""

from flask import Blueprint


bp = Blueprint("attendance", __name__, url_prefix="/attendance")
