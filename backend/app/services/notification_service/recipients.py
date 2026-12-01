"""Who receives a notification. Every lookup is limited to one tenant.

Leave approvers are found with the same rule that authorises a decision
(`leave_approval.can_decide`), so a department manager is only told about
requests they could actually decide, and nobody about their own request.
"""

from app.core.permissions import Permission, Principal
from app.extensions import db
from app.models import User


def active_tenant_users(organisation_id: int) -> list[User]:
    return db.session.query(User).filter(
        User.organisation_id == organisation_id,
        User.is_active.is_(True), User.status == "Active").order_by(User.id).all()


def principal_for(user: User) -> Principal:
    """The user as a Principal; an employee link to another tenant is ignored."""
    employee = user.employee
    if employee is not None and employee.organisation_id != user.organisation_id:
        employee = None
    return Principal(user, employee)


def leave_approvers(request) -> list[User]:
    from app.services.leave_approval import can_decide

    return [user for user in active_tenant_users(request.organisation_id)
            if user.employee_id != request.employee_id
            and can_decide(principal_for(user), request)]


def employee_users(organisation_id: int, employee_id: int) -> list[User]:
    """Active logins linked to one employee record in this tenant."""
    return [user for user in active_tenant_users(organisation_id)
            if user.employee_id == employee_id]


def users_with(organisation_id: int, permission: Permission) -> list[User]:
    """Active logins in one tenant whose role grants `permission`."""
    return [user for user in active_tenant_users(organisation_id)
            if principal_for(user).has(permission)]


def notify_managers(organisation_id: int, title: str, body: str, *,
                    kind="approval", link=None, exclude_user_id=None) -> int:
    """Notify company-wide leave managers (HR and company admins) in one tenant.

    Department managers are deliberately excluded: without a specific request
    there is no department to scope them to. Use `leave_approvers(request)` for
    request-specific notifications.
    """
    from .delivery import notify_users

    managers = [user for user in active_tenant_users(organisation_id)
                if principal_for(user).has(Permission.LEAVE_MANAGE)]
    excluded = (exclude_user_id,) if exclude_user_id else ()
    return notify_users(managers, organisation_id, title, body, kind=kind, link=link,
                        exclude_user_ids=excluded)
