"""Employee payslips (released runs only for self-service)."""

from app.core.errors import NotFoundError
from app.extensions import db
from app.models import PayrollRun, Payslip
from .periods import find_run


# Employees see their own payslips only once payroll is approved: drafts hold
# unapproved figures. Same 'not found' reply, so drafts are not even revealed.
RELEASED_RUN_STATUSES = ("Approved", "Paid")


def employee_payslip(organisation_id: int, employee_id: int, period_or_id,
                     released_only: bool = False) -> dict:
    run = find_run(organisation_id, period_or_id)
    if released_only and run.status not in RELEASED_RUN_STATUSES:
        raise NotFoundError("No payslip exists for that employee in this period.")
    slip = db.session.query(Payslip).filter_by(
        payroll_run_id=run.id, employee_id=employee_id).one_or_none()
    if not slip:
        raise NotFoundError("No payslip exists for that employee in this period.")
    data = slip.to_dict(period=run.period)
    data["organisationName"] = (slip.employee.organisation.name
                                if slip.employee and slip.employee.organisation else None)
    data["payDate"] = run.pay_date.isoformat() if run.pay_date else None
    return data


def employee_payslips(organisation_id: int, employee_id: int, limit: int = 12,
                      released_only: bool = False) -> list[dict]:
    query = (db.session.query(Payslip, PayrollRun)
             .join(PayrollRun, PayrollRun.id == Payslip.payroll_run_id)
             .filter(Payslip.organisation_id == organisation_id,
                     Payslip.employee_id == employee_id))
    if released_only:
        query = query.filter(PayrollRun.status.in_(RELEASED_RUN_STATUSES))
    slips = query.order_by(PayrollRun.period_start.desc()).limit(limit).all()
    return [{**s.to_dict(period=r.period),
             "runId": r.id, "status": r.status,
             "payDate": r.pay_date.isoformat() if r.pay_date else None} for s, r in slips]
