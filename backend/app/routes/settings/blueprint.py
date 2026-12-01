"""The settings blueprint and the helpers its route modules share."""

from flask import Blueprint

from app.core.errors import ValidationError
from app.services import auth_service


bp = Blueprint("settings", __name__, url_prefix="/settings")


def _tenant():
    principal = auth_service.current_principal()
    if principal.organisation_id is None:
        raise ValidationError(message="Organisation settings are unavailable to platform accounts.")
    return principal
