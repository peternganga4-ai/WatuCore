"""The recruitment blueprint and the helpers its route modules share."""

from flask import Blueprint

from app.core.errors import ValidationError


bp = Blueprint("recruitment", __name__, url_prefix="")


def _org(principal):
    if not principal.organisation_id:
        raise ValidationError(message="Recruitment belongs to an organisation workspace.")
    return principal.organisation_id
