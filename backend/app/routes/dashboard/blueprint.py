"""The dashboard blueprint and the helpers its route modules share."""

from flask import Blueprint

from app.core.errors import ValidationError
from app.core.permissions import Permission
from app.routes.common import require
from app.services import auth_service


bp = Blueprint("dashboard", __name__, url_prefix="/dashboard")


def _principal():
    principal = auth_service.current_principal()
    if not principal.organisation_id:
        raise ValidationError(message="Dashboard data belongs to an organisation workspace.")
    require(principal, Permission.ORG_VIEW)
    return principal
