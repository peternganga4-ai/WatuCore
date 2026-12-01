"""Telling employees that their payslip can now be opened.

Availability rule (payroll_service.payslips.RELEASED_RUN_STATUSES): an employee
can read their own payslip only once its run is Approved or Paid. Approval
happens once per run (Approved can only move on to Paid), so this is called
from the Approved transition only.

Recipients: for each payslip in the run, the active logins linked to that
payslip's employee, in the run's tenant, holding PAYSLIP_VIEW_SELF. Deactivated
employees (e.g. leavers paid for a final period) are not notified. Each person
gets their own notification, and anyone who already has the payslip notice for
this period is skipped, so repeating the action never duplicates it.
"""

from app.core.permissions import Permission
from app.extensions import db
from app.models import Employee, Notification, Payslip
from app.services.notification_service import active_tenant_users, notify, principal_for

TITLE = "Payslip available"
# The personal payslip page, open to every tenant role (not payroll management).
LINK = "/app/payslips"


def _body(run) -> str:
    return f"Your payslip for {run.period} is now available."


def payslips_released(run, actor) -> int:
    employee_ids = {row[0] for row in db.session.query(Payslip.employee_id).join(
        Employee, Employee.id == Payslip.employee_id).filter(
        Payslip.payroll_run_id == run.id, Payslip.organisation_id == run.organisation_id,
        Employee.organisation_id == run.organisation_id, Employee.is_active.is_(True))}
    body = _body(run)
    already = {row[0] for row in db.session.query(Notification.user_id).filter(
        Notification.organisation_id == run.organisation_id, Notification.kind == "payroll",
        Notification.title == TITLE, Notification.body == body)}
    sent = 0
    for user in active_tenant_users(run.organisation_id):
        if user.employee_id not in employee_ids or user.id in already:
            continue
        if not principal_for(user).has(Permission.PAYSLIP_VIEW_SELF):
            continue
        already.add(user.id)
        if notify(user.id, run.organisation_id, TITLE, body, kind="payroll", link=LINK):
            sent += 1
    return sent
