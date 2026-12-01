"""Preparing a payroll run (draft payslips for eligible employees)."""

from app.core.errors import ConflictError, ValidationError
from app.extensions import db
from app.models import PayrollRun, Payslip
from app.models.payroll import PayrollComponent
from app.services import payroll_engine
from app.services.payable_employees import payable_employees
from app.utils.dates import naive_utcnow
from .payslip_builder import _employee_components, _payslip_row
from .periods import MONTHS, parse_period


def create_run(organisation_id: int, payload: dict, actor) -> dict:
    start, end, default_pay_date = parse_period(payload["period"])
    period_label = f"{MONTHS[start.month - 1]} {start.year}"

    existing = db.session.query(PayrollRun).filter_by(
        organisation_id=organisation_id, period=period_label
    ).one_or_none()
    if existing and existing.status not in ("Draft", "Cancelled"):
        raise ConflictError(f"A {period_label} payroll run already exists and cannot be replaced.")

    pay_date = payload.get("pay_date") or default_pay_date
    run = existing or PayrollRun(organisation_id=organisation_id, period=period_label,
                                 period_start=start, period_end=end)
    run.pay_date = pay_date
    run.notes = payload.get("notes")
    run.status = "Draft"
    run.is_draft = True
    run.processed_by_id = actor.id if actor else None
    run.processed_at = naive_utcnow()
    if not existing:
        db.session.add(run)
    db.session.flush()

    # Anything previously calculated for this draft is replaced.
    db.session.query(Payslip).filter(Payslip.payroll_run_id == run.id).delete(synchronize_session=False)

    employees = payable_employees(organisation_id, start, end)  # employment overlaps the period
    include = payload.get("include_employee_ids")
    if include:
        employees = [e for e in employees if e.id in set(include)]

    if not employees:
        raise ValidationError(message="There are no active employees to include in this payroll run.")

    components = db.session.query(PayrollComponent).filter_by(
        organisation_id=organisation_id, enabled=True).all()

    totals = {"gross": 0, "deductions": 0, "net": 0, "employer_cost": 0}
    for emp in employees:
        result = payroll_engine.compute_employee_payslip(
            emp, pay_date=pay_date, organisation_id=organisation_id,
            components=components, employee_components=_employee_components(emp),
        )
        db.session.add(_payslip_row(organisation_id, run, emp, result, pay_date))
        totals["gross"] += result["gross"]
        totals["deductions"] += result["deductions"]
        totals["net"] += result["net"]
        totals["employer_cost"] += result["employer_cost"]

    run.employee_count = len(employees)
    run.gross_total = totals["gross"]
    run.deductions_total = totals["deductions"]
    run.net_total = totals["net"]
    run.employer_cost = totals["employer_cost"]

    from app.services.audit_service import audit

    audit("payroll.run_created", actor=actor, resource_type="payroll_run", resource_id=run.id,
          summary=f"{period_label} payroll calculated for {len(employees)} employees",
          organisation_id=organisation_id)
    db.session.commit()
    return run.to_dict()
