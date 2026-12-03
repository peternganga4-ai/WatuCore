"""Leave balances per employee, type and leave year."""

from app.core.errors import PermissionError_
from app.core.permissions import Permission
from app.extensions import db
from app.models import LeaveBalance, LeaveType
from app.services.leave_locks import balance_query
from .types import current_leave_year


def ensure_balances(organisation_id: int, employee_id: int,
                    year: int | None = None) -> list[LeaveBalance]:
    year = year or current_leave_year()
    existing = db.session.query(LeaveBalance).filter_by(
        employee_id=employee_id, leave_year=year).all()
    known = {b.leave_type_id for b in existing}
    created = []
    # Created lazily per active type: a type added mid-year starts at its full
    # entitlement for everyone (no pro-rating).
    for lt in db.session.query(LeaveType).filter_by(
            organisation_id=organisation_id, is_active=True).all():
        if lt.id in known:
            continue
        balance = LeaveBalance(
            organisation_id=organisation_id, employee_id=employee_id, leave_type_id=lt.id,
            leave_year=year, entitled_days=lt.entitlement_days,
            carried_over_days=0, taken_days=0, pending_days=0,
        )
        db.session.add(balance)
        created.append(balance)
    if created:
        db.session.flush()
    return existing + created


def _balance_line(organisation_id, employee_id, leave_type_id, year) -> LeaveBalance:
    # Locked: every caller changes the balance it reads (see leave_locks).
    balance = balance_query(employee_id, leave_type_id, year).one_or_none()
    if balance is None:
        leave_type = db.session.query(LeaveType).filter_by(
            id=leave_type_id, organisation_id=organisation_id).one_or_none()
        balance = LeaveBalance(
            organisation_id=organisation_id, employee_id=employee_id,
            leave_type_id=leave_type_id, leave_year=year,
            entitled_days=leave_type.entitlement_days if leave_type else 0,
            carried_over_days=0, taken_days=0, pending_days=0,
        )
        db.session.add(balance)
        db.session.flush()
    return balance


def employee_balances(principal, employee_ref=None, year: int | None = None) -> list[dict]:
    from app.services.employee_service import resolve_employee

    emp = resolve_employee(principal, employee_ref)
    # Approvers read balances to judge requests; everyone else sees only their own.
    if emp.id != principal.employee_id and not principal.has_any(
            Permission.LEAVE_VIEW_ANY, Permission.LEAVE_APPROVE):
        raise PermissionError_("You can only view your own leave balances.")
    year = year or current_leave_year()
    # A read never writes: a missing row is shown at the type's full entitlement and is
    # created only when leave is applied for, approved or cancelled (_balance_line).
    rows = {b.leave_type_id: b.to_dict() for b in db.session.query(LeaveBalance).filter_by(
        organisation_id=emp.organisation_id, employee_id=emp.id, leave_year=year)}
    for lt in db.session.query(LeaveType).filter_by(
            organisation_id=emp.organisation_id, is_active=True):
        entitled = float(lt.entitlement_days or 0)
        rows.setdefault(lt.id, {"type": lt.name, "typeId": lt.id, "taken": 0.0,
                                "entitled": entitled, "pending": 0.0, "remaining": entitled,
                                "year": year, "color": lt.color or "#5B2BEF"})
    return sorted(rows.values(), key=lambda b: b["type"])
