"""The payroll blueprint and the helpers its route modules share."""

from flask import Blueprint


bp = Blueprint("payroll", __name__, url_prefix="/payroll")


def _org_scope(principal):
    """Payroll is tenant data; the platform operator has no salary rights in it."""
    from app.core.errors import ValidationError

    if not principal.organisation_id:
        raise ValidationError(message="Payroll belongs to an organisation workspace.")
    return principal.organisation_id
