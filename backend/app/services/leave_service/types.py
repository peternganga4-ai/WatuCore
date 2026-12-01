"""Leave types: listing, lookup, creation and updates."""

from datetime import date
from sqlalchemy import func

from app.core.errors import NotFoundError, ValidationError
from app.extensions import db
from app.models import LeaveType
from app.services.audit_service import audit


def current_leave_year() -> int:
    """The leave year balances are keyed by: the calendar year, read on every call.

    It used to be a module constant fixed at import time, so a server started in
    December kept charging the old year's balances after 1 January.
    """
    return date.today().year


def list_leave_types(organisation_id: int, active_only=True) -> list[dict]:
    query = db.session.query(LeaveType).filter(LeaveType.organisation_id == organisation_id)
    if active_only:
        query = query.filter(LeaveType.is_active.is_(True))
    return [t.to_dict() for t in query.order_by(LeaveType.name).all()]


def resolve_type(organisation_id: int, key) -> LeaveType:
    if key is None:
        raise ValidationError({"type": ["Choose a leave type."]})
    query = db.session.query(LeaveType).filter(LeaveType.organisation_id == organisation_id)
    if str(key).isdigit():
        leave_type = query.filter(LeaveType.id == int(key)).one_or_none()
    else:
        leave_type = query.filter(func.lower(LeaveType.name) == str(key).lower()).one_or_none()
        # "Annual Leave" also finds a type named "Annual", so either form of the name works.
        short_name = str(key).lower().replace(" leave", "")
        leave_type = leave_type or query.filter(
            func.lower(LeaveType.name) == short_name).one_or_none()
    if not leave_type:
        raise ValidationError({"type": ["That leave type does not exist in your organisation."]})
    return leave_type


def create_leave_type(principal, payload: dict) -> dict:
    # Names are unique per tenant (ignoring case) because requests may name the type.
    clash = db.session.query(LeaveType.id).filter(
        LeaveType.organisation_id == principal.organisation_id,
        func.lower(LeaveType.name) == payload["name"].lower()).first()
    if clash:
        raise ValidationError({"name": ["A leave type with that name already exists."]})
    lt = LeaveType(organisation_id=principal.organisation_id, **payload)
    db.session.add(lt)
    audit("leave_type.created", actor=principal.user, resource_type="leave_type",
          summary=f"Leave type {lt.name} created", organisation_id=principal.organisation_id)
    db.session.commit()
    return lt.to_dict()


def update_leave_type(principal, type_id: int, payload: dict) -> dict:
    lt = db.session.query(LeaveType).filter_by(
        id=type_id, organisation_id=principal.organisation_id).one_or_none()
    if not lt:
        raise NotFoundError("That leave type could not be found.")
    for key, value in payload.items():
        # A new entitlement applies to balances created later; existing balances keep theirs.
        if hasattr(lt, key) and value is not None:
            setattr(lt, key, value)
    db.session.commit()
    return lt.to_dict()
