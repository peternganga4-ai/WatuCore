"""Current-period payroll totals."""

from datetime import date

from app.extensions import db
from app.models import PayrollRun, Payslip
from app.services import payroll_engine


def _using_placeholder_tables(organisation_id: int, pay_date: date) -> bool:
    """True while any statutory table in force is a demo/unverified one."""
    return any(payroll_engine.is_illustrative_scheme(
        payroll_engine.resolve_scheme(code, pay_date, organisation_id))
        for code in ("PAYE", "NSSF", "SHA", "AHL"))


def current_totals(organisation_id: int) -> dict:
    run = (db.session.query(PayrollRun)
           .filter(PayrollRun.organisation_id == organisation_id)
           .order_by(PayrollRun.period_start.desc()).first())
    # The run before the latest one, to show the change in gross and net pay.
    previous = (db.session.query(PayrollRun)
                .filter(PayrollRun.organisation_id == organisation_id,
                        PayrollRun.period_start < (run.period_start if run else date.today()))
                .order_by(PayrollRun.period_start.desc()).first())
    if not run:
        return {"period": None, "gross": 0, "deductions": 0, "net": 0,
                "employees": 0, "status": "None", "trend": [], "illustrative": True}

    def delta(field):
        if not previous or not getattr(previous, field):
            return None
        prev = getattr(previous, field)
        return round((getattr(run, field) - prev) / prev * 100, 1)

    # Headline totals are the run's stored figures; statutory splits are summed from payslips.
    slips = db.session.query(Payslip).filter(Payslip.payroll_run_id == run.id).all()
    return {
        "period": run.period,
        "runId": run.id,
        "gross": run.gross_total,
        "deductions": run.deductions_total,
        "net": run.net_total,
        "employerCost": run.employer_cost,
        "employees": run.employee_count,
        "status": run.status,
        "payDate": run.pay_date.isoformat() if run.pay_date else None,
        "grossChange": delta("gross_total"),
        "netChange": delta("net_total"),
        "components": {
            "paye": sum(s.paye for s in slips),
            "nssf": sum(s.nssf for s in slips),
            "sha": sum(s.sha for s in slips),
            "ahl": sum(s.ahl for s in slips),
            "other": sum(s.other for s in slips),
        },
        # Marked illustrative when every payslip used demo statutory tables, or none exist.
        "illustrative": all(s.is_illustrative for s in slips) if slips else True,
    }
