"""Notifications to administrators about people joining or leaving the workspace.

Rules:
- Invitation accepted: the administrator who sent the invitation (the actor of
  its "user.invited" audit row), if that login is still active in the same
  tenant and may still manage users. Otherwise every active user-manager in the
  tenant. The new user is never notified about their own acceptance.
- Employee deactivated: every active HR manager / company admin in the tenant
  (EMPLOYEE_DEACTIVATE holders) plus the employee's direct manager's active
  login(s). The person who deactivated them is excluded; anyone qualifying
  twice is notified once. The deactivated employee's own logins are already
  inactive and are never told.
- Content is a name only: no email, token, activation link, reason or exit notes.
- Called inside the business transaction; never commits.
"""

from app.core.permissions import Permission
from app.extensions import db
from app.models import AuditLog, Employee, User
from app.services.notification_service import (
    active_tenant_users, employee_users, notify_users, principal_for)


def _holders(organisation_id: int, permission) -> list[User]:
    return [u for u in active_tenant_users(organisation_id) if principal_for(u).has(permission)]


def _inviter(user) -> User | None:
    actor_id = db.session.query(AuditLog.actor_id).filter(
        AuditLog.organisation_id == user.organisation_id, AuditLog.action == "user.invited",
        AuditLog.resource_type == "user", AuditLog.resource_id == str(user.id),
    ).order_by(AuditLog.id).limit(1).scalar()
    inviter = db.session.get(User, actor_id) if actor_id else None
    if inviter is None or inviter.organisation_id != user.organisation_id:
        return None
    if not (inviter.is_active and inviter.status == "Active"):
        return None
    return inviter if principal_for(inviter).has(Permission.USER_MANAGE) else None


def invitation_accepted(user) -> int:
    inviter = _inviter(user)
    recipients = [inviter] if inviter else _holders(user.organisation_id, Permission.USER_MANAGE)
    return notify_users(recipients, user.organisation_id, "Invitation accepted",
                        f"{user.name} accepted their invitation and can now sign in.",
                        kind="account", link="/app/users", exclude_user_ids=(user.id,))


def employee_deactivated(employee, actor) -> int:
    recipients = _holders(employee.organisation_id, Permission.EMPLOYEE_DEACTIVATE)
    manager = db.session.get(Employee, employee.manager_id) if employee.manager_id else None
    if manager is not None and manager.organisation_id == employee.organisation_id:
        recipients += employee_users(employee.organisation_id, manager.id)
    return notify_users(recipients, employee.organisation_id, "Employee deactivated",
                        f"{employee.full_name} was deactivated.", kind="account",
                        link="/app/employees", exclude_user_ids=(actor.id,))
