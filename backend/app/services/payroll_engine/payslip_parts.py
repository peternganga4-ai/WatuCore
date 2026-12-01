"""Building blocks of one payslip: custom components, statutory amounts, lines, snapshot."""

from .contributions import _no_contribution, _no_paye, _simple_contribution, compute_tiered
from .paye import compute_paye
from .schemes import _money


def _component_lines(basic: int, allowances: int, components, employee_components) -> tuple:
    """Custom earnings/deductions from employee and organisation pay components."""
    earning_lines: list[dict] = []
    deduction_lines: list[dict] = []
    extra_earnings = 0
    custom_deductions = 0

    for ec in employee_components or []:
        comp = ec.component
        if comp is None or not comp.enabled or not ec.is_active:
            continue
        amount = int(ec.amount or 0)
        if comp.kind == "earning":
            extra_earnings += amount
            earning_lines.append({"label": comp.name, "code": comp.code, "amount": amount})
        elif comp.kind == "deduction":
            custom_deductions += amount
            deduction_lines.append({"label": comp.name, "code": comp.code, "amount": amount})

    for comp in components or []:
        if not comp.enabled or comp.builtin_code or comp.kind == "employer":
            continue  # builtin schemes are computed below, not taken from config
        if comp.calculation == "percent_gross":
            amount = _money((basic + allowances + extra_earnings) * float(comp.percent or 0))
        elif comp.calculation == "percent_basic":
            amount = _money(basic * float(comp.percent or 0))
        else:
            amount = int(comp.amount or 0)
        if amount <= 0:
            continue
        if comp.kind == "earning":
            extra_earnings += amount
            earning_lines.append({"label": comp.name, "code": comp.code, "amount": amount})
        else:
            custom_deductions += amount
            deduction_lines.append({"label": comp.name, "code": comp.code, "amount": amount})
    return extra_earnings, custom_deductions, earning_lines, deduction_lines


def _statutory(gross: int, schemes: dict) -> tuple:
    """NSSF, SHA, AHL, taxable pay and PAYE for one gross amount, from the schemes in force."""
    nssf = compute_tiered(gross, schemes["NSSF"], "employee") if schemes["NSSF"] else _no_contribution()
    sha_base = gross
    sha = _simple_contribution(sha_base, schemes["SHA"]) if schemes["SHA"] else _no_contribution()
    ahl = _simple_contribution(gross, schemes["AHL"]) if schemes["AHL"] else _no_contribution()

    # Taxable pay = gross minus pre-tax deductions (NSSF is pre-tax in Kenya; the
    # scheme's rules decide whether SHA is too, so the law lives in data).
    paye_rules = (schemes["PAYE"].rules or {}) if schemes["PAYE"] else {}
    pre_tax_codes = set(paye_rules.get("pre_tax_deductions", ["NSSF"]))
    taxable_pay = gross
    if "NSSF" in pre_tax_codes:
        taxable_pay -= nssf["employee"]
    if "SHA" in pre_tax_codes:
        taxable_pay -= sha["employee"]
    if "AHL" in pre_tax_codes:
        taxable_pay -= ahl["employee"]
    taxable_pay = max(0, taxable_pay)

    paye_result = compute_paye(
        taxable_pay,
        schemes["PAYE"],
        insurance_relief_base=sha["employee"],
    ) if schemes["PAYE"] else _no_paye()
    return nssf, sha, ahl, taxable_pay, paye_result


def _add_statutory_lines(deduction_lines, paye, taxable_pay, nssf, sha, ahl) -> None:
    """Statutory lines go first on the payslip, in the order AHL, SHA, NSSF, PAYE."""
    if paye:
        deduction_lines.insert(0, {"label": "PAYE", "code": "PAYE", "amount": paye,
                                   "taxable": taxable_pay})
    if nssf["employee"]:
        deduction_lines.insert(0, {"label": "NSSF", "code": "NSSF", "amount": nssf["employee"],
                                   "base": nssf["base"]})
    if sha["employee"]:
        deduction_lines.insert(0, {"label": "SHA", "code": "SHA", "amount": sha["employee"],
                                   "base": sha["base"]})
    if ahl["employee"]:
        deduction_lines.insert(0, {"label": "AHL", "code": "AHL", "amount": ahl["employee"],
                                   "base": ahl["base"]})


def _scheme_snapshot(schemes: dict) -> dict:
    """Which scheme versions and rules produced this payslip (kept for audit)."""
    return {
        code: {"version": s.version, "effectiveFrom": s.effective_from.isoformat(),
               "method": s.method,
               "employeeRate": float(s.employee_rate) if s.employee_rate is not None else None,
               "employerRate": float(s.employer_rate) if s.employer_rate is not None else None,
               "rules": s.rules or {}}
        for code, s in schemes.items() if s is not None
    }
