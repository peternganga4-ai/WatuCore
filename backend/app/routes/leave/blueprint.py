"""The leave blueprint and the helpers its route modules share."""

from flask import Blueprint


bp = Blueprint("leave", __name__, url_prefix="")
