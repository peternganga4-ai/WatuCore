"""Building one employee's draft payslip row from the engine's result."""

from app.extensions import db
from app.models import Payslip
from app.utils.dates import naive_utcnow
from .totals import _using_placeholder_tables


def _employee_components(emp) -> list:
    """The employee's own active pay components (allowances, deductions)."""
    from app.models.payroll import EmployeeComponent

    return db.session.query(EmployeeComponent).filter(
        EmployeeComponent.employee_id == emp.id,
        EmployeeComponent.is_active.is_(True),
    ).all()


def _payslip_row(organisation_id: int, run, emp, result: dict, pay_date) -> Payslip:
    """The draft payslip for one employee, from the engine's calculation result."""
    return Payslip(
        organisation_id=organisation_id,
        payroll_run_id=run.id,
        employee_id=emp.id,
        basic=result["basic"],
        allowances=result["allowances"] + result["extra_earnings"],
        gross=result["gross"],
        paye=result["paye"],
        nssf=result["nssf"],
        sha=result["sha"],
        ahl=result["ahl"],
        other=result["other"],
        deductions=result["deductions"],
        net=result["net"],
        employer_nssf=result["employer_nssf"],
        employer_sha=result["employer_sha"],
        employer_ahl=result["employer_ahl"],
        tax_relief=result["tax_relief"],
        taxable_pay=result["taxable_pay"],
        lines=result["lines"],
        scheme_snapshot=result["scheme_snapshot"],
        generated_at=naive_utcnow(),
        is_illustrative=_using_placeholder_tables(organisation_id, pay_date),
    )
