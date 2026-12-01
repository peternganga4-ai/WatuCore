from flask import request

from app.extensions import db
from app.models import AuditLog, User
from app.models.employee import Employee
from app.utils.dates import iso
from app.utils.request_ip import client_ip


def _request_context() -> tuple[str | None, str | None]:
    try:
        agent = (request.headers.get("User-Agent") or "")[:300] or None
        return client_ip(), agent
    except RuntimeError:  # outside an application/request context
        return None, None


def audit(action: str, *, actor=None, resource_type: str | None = None,
          resource_id=None, summary: str | None = None,
          organisation_id=None, status: str = "success", meta: dict | None = None) -> None:
    """Record an auditable action. Callers commit the session themselves, so the
    audit row lands in the same transaction as the change it describes."""
    user = None
    employee = None
    if actor is not None:
        if isinstance(actor, User):
            user = actor
        elif isinstance(actor, Employee):
            employee = actor
            user = actor.user_account

    # Fall back to the actor's tenant so rows stay scoped; only platform actions have none.
    if organisation_id is None and user is not None:
        organisation_id = user.organisation_id
    if organisation_id is None and employee is not None:
        organisation_id = employee.organisation_id

    ip, agent = _request_context()
    db.session.add(
        AuditLog(
            organisation_id=organisation_id,
            actor_id=user.id if user else None,
            # Name and role are copied so the trail stays readable after an account changes or goes.
            actor_name=user.name if user else (employee.full_name if employee else "System"),
            actor_role=user.role if user else "employee",
            action=action,
            resource_type=resource_type,
            resource_id=str(resource_id) if resource_id is not None else None,
            summary=summary,
            ip_address=ip,
            user_agent=agent,
            status=status,
            meta=meta,
        )
    )


def list_audit_logs(*, organisation_id, page=1, per_page=50, action=None, actor_id=None, q=None):
    # Tenant admins see only their own organisation's trail.
    query = db.session.query(AuditLog).filter(AuditLog.organisation_id == organisation_id)
    if action:
        query = query.filter(AuditLog.action.ilike(f"{action}%"))
    if actor_id:
        query = query.filter(AuditLog.actor_id == actor_id)
    if q:
        like = f"%{q}%"
        query = query.filter(
            db.or_(AuditLog.summary.ilike(like), AuditLog.actor_name.ilike(like),
                   AuditLog.action.ilike(like))
        )
    total = query.count()
    rows = (
        query.order_by(AuditLog.created_at.desc())
        .offset((page - 1) * per_page)
        .limit(per_page)
        .all()
    )
    return {
        "items": [r.to_dict() for r in rows],
        "pagination": {"page": page, "perPage": per_page, "total": total,
                       "pages": max(1, -(-total // per_page))},
    }


def list_platform_audit_logs(page=1, per_page=50):
    # Every tenant's rows: served only by the platform console.
    query = db.session.query(AuditLog)
    total = query.count()
    rows = query.order_by(AuditLog.created_at.desc()).offset((page - 1) * per_page).limit(per_page).all()
    return {"items": [r.to_dict() for r in rows],
            "pagination": {"page": page, "perPage": per_page, "total": total,
                           "pages": max(1, -(-total // per_page))}}


__all__ = ["audit", "list_audit_logs", "iso"]
