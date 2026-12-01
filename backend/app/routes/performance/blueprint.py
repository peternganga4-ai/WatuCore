"""The performance blueprint and the helpers its route modules share."""

from flask import Blueprint

from app.core.errors import ValidationError


bp = Blueprint("performance", __name__, url_prefix="/performance")


def _org(principal):
    if not principal.organisation_id:
        raise ValidationError(message="Performance data belongs to an organisation workspace.")
    return principal.organisation_id
