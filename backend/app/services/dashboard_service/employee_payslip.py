"""The employee dashboard's payslip card: an explicit status, never a fake Ksh 0."""

from app.extensions import db
from app.models import PayrollRun
from app.services.payroll_service.payslips import RELEASED_RUN_STATUSES, employee_payslips

# Card statuses, so "nothing processed" is never shown as "zero pay":
# released      the latest payroll run is Approved/Paid and includes this employee
# pending       the latest run is still Draft, Processing or Pending Approval
# no_salary     no basic salary is configured, so payroll cannot include them
# not_processed no payroll run yet, or the latest released run left them out


def _latest_run(organisation_id: int):
    return (db.session.query(PayrollRun)
            .filter(PayrollRun.organisation_id == organisation_id,
                    PayrollRun.status != "Cancelled")
            .order_by(PayrollRun.period_start.desc()).first())


def _status(run, slip, employee) -> str:
    if run and run.status in RELEASED_RUN_STATUSES and slip and slip["runId"] == run.id:
        return "released"
    if not employee.basic_salary:
        return "no_salary"
    if run and run.status not in RELEASED_RUN_STATUSES:
        return "pending"
    return "not_processed"


def payslip_summary(organisation_id: int, employee) -> dict:
    """Status of the employee's latest payslip. Figures come from released runs only."""
    run = _latest_run(organisation_id)
    released = employee_payslips(organisation_id, employee.id, limit=1, released_only=True)
    slip = released[0] if released else None
    status = _status(run, slip, employee)
    current = status in ("released", "pending")
    return {"payslipStatus": status,
            "payslipPeriod": run.period if run and current else None,
            "nextPayslip": run.pay_date.isoformat() if current and run.pay_date else None,
            "nextPayslipAmount": int(slip["net"]) if status == "released" else None,
            "lastPayslip": ({"period": slip["period"], "net": int(slip["net"]),
                             "payDate": slip["payDate"]} if slip else None)}
