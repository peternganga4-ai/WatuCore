"""The comms blueprint shared by the notification and announcement routes."""

from flask import Blueprint


bp = Blueprint("comms", __name__, url_prefix="")
