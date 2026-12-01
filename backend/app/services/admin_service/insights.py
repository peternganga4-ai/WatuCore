"""Roles and the tenant audit log."""

from datetime import date
from sqlalchemy import func

from app.core.permissions import ROLE_LABELS
from app.core.role_delegation import can_assign_role
from app.extensions import db
from app.models import Department, User
from app.services.audit_service import list_audit_logs


def list_roles(principal) -> list[dict]:
    """Every role, flagged with whether *this* caller may assign it (backend rule)."""
    from app.core.permissions import ROLE_PERMISSIONS

    return [{"key": key, "name": label,
             "permissions": sorted(p.value for p in ROLE_PERMISSIONS.get(key, ())),
             "assignable": can_assign_role(principal.role, key)}
            for key, label in ROLE_LABELS.items()]


def audit_logs(principal, **filters) -> dict:
    return list_audit_logs(organisation_id=principal.organisation_id, **filters)


def audit_summary(principal) -> dict:
    org_id = principal.organisation_id
    today = date.today()
    from app.models import AuditLog

    total = db.session.query(func.count(User.id)).filter(
        User.organisation_id == org_id).scalar() or 0

    return {
        "users": total,
        "activeUsers": db.session.query(func.count(User.id)).filter(
            User.organisation_id == org_id, User.is_active.is_(True)).scalar() or 0,
        "departments": db.session.query(func.count(Department.id)).filter(
            Department.organisation_id == org_id).scalar() or 0,
        "eventsToday": db.session.query(func.count(AuditLog.id)).filter(
            AuditLog.organisation_id == org_id,
            func.date(AuditLog.created_at) == today).scalar() or 0,
    }
