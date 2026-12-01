"""Run lists, the payroll register and trend."""

from app.extensions import db
from app.models import Employee, PayrollRun, Payslip
from .periods import find_run


def list_runs(organisation_id: int, *, status: str | None = None, page=1, per_page=50) -> dict:
    query = db.session.query(PayrollRun).filter(PayrollRun.organisation_id == organisation_id)
    if status:
        query = query.filter(PayrollRun.status == status)
    total = query.count()
    rows = (query.order_by(PayrollRun.period_start.desc())
            .offset((page - 1) * per_page).limit(per_page).all())
    # "current" is the newest run not yet approved or paid.
    latest = db.session.query(PayrollRun).filter(
        PayrollRun.organisation_id == organisation_id,
        PayrollRun.status.in_(("Draft", "Processing", "Pending Approval")),
    ).order_by(PayrollRun.period_start.desc()).first()
    return {
        "items": [r.to_dict() for r in rows],
        "pagination": {"page": page, "perPage": per_page, "total": total,
                       "pages": max(1, -(-total // per_page))},
        "current": latest.to_dict() if latest else None,
    }


def get_register(organisation_id: int, period_or_id) -> dict:
    run = find_run(organisation_id, period_or_id)
    slips = (db.session.query(Payslip)
             .filter(Payslip.payroll_run_id == run.id)
             .join(Employee, Employee.id == Payslip.employee_id)
             .order_by(Employee.employee_number).all())
    return {
        # Headline totals are the run's stored figures; the columns are summed from its payslips.
        "run": run.to_dict(),
        "rows": [s.to_dict(period=run.period) for s in slips],
        "totals": {
            "basic": sum(s.basic for s in slips),
            "allowances": sum(s.allowances for s in slips),
            "gross": run.gross_total,
            "paye": sum(s.paye for s in slips),
            "nssf": sum(s.nssf for s in slips),
            "sha": sum(s.sha for s in slips),
            "ahl": sum(s.ahl for s in slips),
            "other": sum(s.other for s in slips),
            "deductions": run.deductions_total,
            "net": run.net_total,
            "employerCost": run.employer_cost,
        },
        "illustrative": all(s.is_illustrative for s in slips) if slips else True,
    }


def trend(organisation_id: int, months: int = 6) -> list[dict]:
    runs = (db.session.query(PayrollRun)
            .filter(PayrollRun.organisation_id == organisation_id,
                    PayrollRun.status.in_(("Paid", "Approved", "Pending Approval", "Draft")))
            .order_by(PayrollRun.period_start.desc()).limit(months).all())
    runs.reverse()
    return [{"label": r.period.split(" ")[0][:3], "period": r.period,
             "gross": r.gross_total, "net": r.net_total, "status": r.status} for r in runs]
