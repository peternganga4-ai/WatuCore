"""Calculating one employee's payslip (amounts plus the audit breakdown)."""

from datetime import date

from app.models import Employee
from app.models.payroll import EmployeeComponent, PayrollComponent
from .payslip_parts import _add_statutory_lines, _component_lines, _scheme_snapshot, _statutory
from .schemes import resolve_scheme


def compute_employee_payslip(employee: Employee, *, pay_date: date, organisation_id: int,
                             components: list[PayrollComponent] | None = None,
                             employee_components: list[EmployeeComponent] | None = None) -> dict:
    """Calculate one employee's pay. Returns amounts + the audit breakdown."""
    basic = int(employee.basic_salary or 0)
    allowances = int(employee.allowances or 0)
    extra_earnings, custom_deductions, earning_lines, deduction_lines = _component_lines(
        basic, allowances, components, employee_components)
    gross = basic + allowances + extra_earnings

    # Rates in force on the pay date: recalculating an old period uses that period's rates.
    schemes = {code: resolve_scheme(code, pay_date, organisation_id)
               for code in ("PAYE", "NSSF", "SHA", "AHL")}
    nssf, sha, ahl, taxable_pay, paye_result = _statutory(gross, schemes)

    paye = paye_result["paye"]
    other = custom_deductions
    deductions = paye + nssf["employee"] + sha["employee"] + ahl["employee"] + other
    # Net pay is floored at zero; any excess deduction is not carried forward.
    net = max(0, gross - deductions)
    _add_statutory_lines(deduction_lines, paye, taxable_pay, nssf, sha, ahl)
    # Employer contributions are a company cost, never deducted from the employee.
    employer_cost = gross + nssf["employer"] + sha["employer"] + ahl["employer"]

    return {
        "basic": basic,
        "allowances": allowances,
        "extra_earnings": extra_earnings,
        "gross": gross,
        "paye": paye,
        "nssf": nssf["employee"],
        "sha": sha["employee"],
        "ahl": ahl["employee"],
        "other": other,
        "deductions": deductions,
        "net": net,
        "employer_nssf": nssf["employer"],
        "employer_sha": sha["employer"],
        "employer_ahl": ahl["employer"],
        "employer_cost": employer_cost,
        "tax_relief": paye_result["personal_relief"],
        "taxable_pay": taxable_pay,
        "lines": {
            "earnings": [
                {"label": "Basic salary", "code": "BASIC", "amount": basic},
                {"label": "Allowances", "code": "ALLOW", "amount": allowances},
                *earning_lines,
            ],
            "deductions": deduction_lines,
            "employer": [
                {"label": "Employer NSSF", "code": "NSSF-ER", "amount": nssf["employer"]},
                {"label": "Employer SHA", "code": "SHA-ER", "amount": sha["employer"]},
                {"label": "Employer AHL", "code": "AHL-ER", "amount": ahl["employer"]},
            ],
            "payeBands": paye_result["bands"],
            "nssfTiers": nssf["tiers"],
        },
        # The scheme versions used are stored with the payslip so it can be audited later.
        "scheme_snapshot": _scheme_snapshot(schemes),
    }
