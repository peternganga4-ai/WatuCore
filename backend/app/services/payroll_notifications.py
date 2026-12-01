"""In-app notifications for the payroll run workflow (maker-checker).

Rules (statuses come from payroll_status.TRANSITIONS):
- Submitted (Draft/Processing -> Pending Approval): every active user in the
  tenant holding PAYROLL_APPROVE (company admins, HR managers). Department
  managers hold no payroll rights and are never told. The preparer and the
  submitter are excluded: they may not approve their own run.
- Approved: the preparer is told; each employee whose payslip is in the run is
  told it is available (see payslip_notifications.py).
- Returned (Pending Approval -> Draft): the preparer is told it came back for
  correction. This is how an approver rejects a run; there is no separate
  "Rejected" status. A failed approval attempt (payroll_status._refuse) is an
  unauthorised action and notifies nobody.
- Cancelled: the preparer is told, unless they cancelled it themselves.
- Privacy: only the period name and a status, never amounts, deductions, bank
  or tax details, or comments. Links point at the payroll page, not a record.
- Called inside change_status before its commit and never commits itself.
"""

from app.core.permissions import Permission
from app.extensions import db
from app.models import User
from app.services.notification_service import active_tenant_users, notify_users, principal_for
from app.services.payslip_notifications import payslips_released

LINK = "/app/payroll"


def _approvers(organisation_id: int) -> list[User]:
    return [user for user in active_tenant_users(organisation_id)
            if principal_for(user).has(Permission.PAYROLL_APPROVE)]


def _preparer(run) -> list[User]:
    """The run's preparer, if still an active login in the run's own tenant."""
    user = db.session.get(User, run.processed_by_id) if run.processed_by_id else None
    same_tenant = user is not None and user.organisation_id == run.organisation_id
    if same_tenant and user.is_active and user.status == "Active":
        return [user]
    return []


def _tell(users, run, title: str, body: str, actor, extra_excluded=()) -> int:
    return notify_users(users, run.organisation_id, title, body, kind="payroll", link=LINK,
                        exclude_user_ids=(actor.id, *extra_excluded))


def payroll_status_changed(run, previous: str, actor) -> int:
    """Notify for one successful transition `previous` -> `run.status`."""
    period, status = run.period, run.status
    if status == "Pending Approval":
        return _tell(_approvers(run.organisation_id), run, "Payroll awaiting approval",
                     f"The {period} payroll run was submitted for approval.", actor,
                     extra_excluded=(run.processed_by_id,) if run.processed_by_id else ())
    if status == "Approved":
        sent = _tell(_preparer(run), run, "Payroll approved",
                     f"The {period} payroll run you prepared was approved.", actor)
        return sent + payslips_released(run, actor)
    if status == "Draft" and previous == "Pending Approval":
        return _tell(_preparer(run), run, "Payroll returned for correction",
                     f"The {period} payroll run was returned to draft for correction.", actor)
    if status == "Cancelled":
        return _tell(_preparer(run), run, "Payroll cancelled",
                     f"The {period} payroll run was cancelled.", actor)
    return 0
