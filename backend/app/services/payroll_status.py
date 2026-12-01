"""Payroll run status workflow with maker-checker.

Draft -> Pending Approval -> Approved -> Paid (or Cancelled before approval).
- A Draft can no longer jump straight to Approved: it must be submitted first.
- Approval needs PAYROLL_APPROVE AND must come from someone other than the
  person who prepared the run (processed_by_id). There is deliberately no
  sole-approver bypass: in a one-admin company the run stays unapproved until
  a second authorised approver exists.
- Refused approvals are audited (status "security") before the error is raised.
- A run calculated with demo/unverified statutory tables (any payslip flagged
  is_illustrative) can be drafted and reviewed but never approved or paid; it
  must be recalculated after verified tables are loaded.
"""

from app.core.errors import PermissionError_, ValidationError
from app.core.permissions import Permission, permissions_for
from app.extensions import db
from app.models import Payslip
from app.services.audit_service import audit
from app.utils.dates import naive_utcnow

TRANSITIONS = {
    "Draft": {"Pending Approval", "Cancelled", "Draft"},
    "Processing": {"Pending Approval", "Cancelled"},
    "Pending Approval": {"Approved", "Draft", "Cancelled"},
    "Approved": {"Paid"},
    "Paid": set(),
    "Cancelled": set(),
}


def _refuse(organisation_id: int, run, actor, reason: str) -> None:
    audit("payroll.approval_refused", actor=actor, resource_type="payroll_run",
          resource_id=run.id, summary=f"{run.period} payroll approval refused: {reason}",
          organisation_id=organisation_id, status="security")
    db.session.commit()  # keep the audit row; the request then fails
    raise PermissionError_(reason)


ILLUSTRATIVE = ("This payroll was calculated with demo statutory tables. Load verified "
                "PAYE, NSSF, SHA and AHL tables and recalculate before approving or paying it.")


def _refuse_illustrative(run) -> None:
    flagged = db.session.query(Payslip.id).filter(
        Payslip.payroll_run_id == run.id, Payslip.is_illustrative.is_(True)).first()
    if flagged is not None:
        raise ValidationError({"status": [ILLUSTRATIVE]}, message=ILLUSTRATIVE)


def _check_approver(organisation_id: int, run, actor) -> None:
    if Permission.PAYROLL_APPROVE not in permissions_for(actor.role):
        _refuse(organisation_id, run, actor, "Only a payroll approver can approve a payroll run.")
    if run.processed_by_id is not None and run.processed_by_id == actor.id:
        _refuse(organisation_id, run, actor,
                "The person who prepared this payroll run cannot also approve it.")


def change_status(organisation_id: int, run_id: int, status: str, actor) -> dict:
    from app.services.payroll_notifications import payroll_status_changed
    from app.services.payroll_service import get_run

    run = get_run(organisation_id, run_id)
    current = run.status
    if status == current:
        return run.to_dict()
    if status not in TRANSITIONS.get(current, set()):
        raise ValidationError({"status": [f"A {current} payroll run cannot move to {status}."]})
    if status == "Approved":
        _check_approver(organisation_id, run, actor)
    if status in ("Approved", "Paid"):
        _refuse_illustrative(run)  # after authorisation, so refusals are still audited

    run.status = status
    run.is_draft = status in ("Draft", "Cancelled")
    if status == "Approved":
        run.approved_by_id = actor.id
        run.approved_at = naive_utcnow()
    elif status == "Paid":
        run.paid_at = naive_utcnow()
    payroll_status_changed(run, current, actor)  # same transaction as the change
    audit(f"payroll.{status.lower().replace(' ', '_')}", actor=actor, resource_type="payroll_run",
          resource_id=run.id, summary=f"{run.period} payroll moved to {status}",
          organisation_id=organisation_id)
    db.session.commit()
    return run.to_dict()
