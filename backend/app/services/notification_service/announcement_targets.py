"""Server-side validation of an announcement's audience and expiry.

Rules (fail closed; nothing here ever widens an audience):
- "all": no reference; any supplied reference is discarded.
- "department": an active department of the author's own organisation.
- "role": one of the tenant roles (never the platform super admin).
- "employee": an active employee of the author's own organisation.
- A missing, malformed or other-tenant reference is refused with a field
  error; it is never stored and never treated as "all".
- Expiry is a date (the column is a Date): the announcement is shown up to and
  including that day. It may not already be in the past.
"""

from datetime import date

from app.core.errors import ValidationError
from app.core.permissions import Role
from app.extensions import db
from app.models import Department, Employee

AUDIENCES = ("all", "department", "role", "employee")
TENANT_ROLES = tuple(r.value for r in Role if r is not Role.SUPER_ADMIN)


def _refuse(message: str):
    raise ValidationError({"audienceRef": [message]}, message=message)


def _int(ref) -> int:
    try:
        return int(str(ref).strip())
    except (TypeError, ValueError):
        _refuse("Choose a valid target for this audience.")


def validated_audience(organisation_id: int, audience: str, ref) -> tuple[str, str | None]:
    """Return (audience, reference) safe to store, or raise ValidationError."""
    if audience not in AUDIENCES:
        raise ValidationError({"audience": ["Choose who should see this announcement."]})
    if audience == "all":
        return audience, None
    if ref in (None, ""):
        _refuse("Choose who should receive this announcement.")
    if audience == "role":
        if str(ref) not in TENANT_ROLES:
            _refuse("Choose a valid role.")
        return audience, str(ref)
    model = Department if audience == "department" else Employee
    query = db.session.query(model).filter_by(
        id=_int(ref), organisation_id=organisation_id, is_active=True)
    if model is Employee:
        query = query.filter(Employee.deleted_at.is_(None))
    target = query.one_or_none()
    if target is None:  # unknown, inactive or another tenant's: same answer
        _refuse(f"Choose a {audience} from your organisation.")
    return audience, str(target.id)


def validated_expiry(expires_on: date | None, today: date | None = None) -> date | None:
    if expires_on is not None and expires_on < (today or date.today()):
        raise ValidationError({"expiresOn": ["The expiry date cannot be in the past."]})
    return expires_on
