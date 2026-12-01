"""Tiered (NSSF-style) and flat-rate (SHA/AHL-style) contributions."""

from app.models import StatutoryScheme
from .schemes import _money


def compute_tiered(base: int, scheme: StatutoryScheme, who: str = "employee") -> dict:
    """Tiered contribution (NSSF-style): tiers are slices of pensionable pay,
    each with its own rate.

    rules["tiers"] = [{"up_to": 8000, "employee": 0.06, "employer": 0.06},
                      {"up_to": 72000, "employee": 0.06, "employer": 0.06}]
    rules may also carry a flat "max_base" cap.
    """
    rules = scheme.rules or {}
    tiers = rules.get("tiers")
    if not tiers:
        return _simple_contribution(base, scheme, who)

    ceiling = rules.get("max_base")
    payable_base = min(base, int(ceiling)) if ceiling else base

    employee_total = 0.0
    employer_total = 0.0
    lower = 0
    detail = []
    for tier in tiers:
        up_to = tier.get("up_to")
        slice_hi = int(up_to) if up_to is not None else payable_base
        slice_amount = max(0, min(payable_base, slice_hi) - lower)
        if slice_amount <= 0:
            lower = slice_hi
            continue
        emp_rate = float(tier.get("employee", 0) or 0)
        er_rate = float(tier.get("employer", 0) or 0)
        employee_total += slice_amount * emp_rate
        employer_total += slice_amount * er_rate
        detail.append({"tier": len(detail) + 1, "base": slice_amount,
                       "employee": _money(slice_amount * emp_rate),
                       "employer": _money(slice_amount * er_rate)})
        lower = slice_hi
        if lower >= payable_base:
            break

    return {
        "employee": _money(employee_total),
        "employer": _money(employer_total),
        "base": payable_base,
        "tiers": detail,
    }


def _simple_contribution(base: int, scheme: StatutoryScheme, who: str = "employee") -> dict:
    """Percentage-of-gross contribution with an optional ceiling (SHA / AHL style)."""
    rules = scheme.rules or {}
    ceiling = rules.get("max_base") or rules.get("ceiling")
    floor = rules.get("min_base") or 0
    payable_base = base
    if ceiling:
        payable_base = min(payable_base, int(ceiling))
    payable_base = max(payable_base, int(floor))

    emp_rate = float(scheme.employee_rate or rules.get("employee_rate", 0) or 0)
    er_rate = float(scheme.employer_rate or rules.get("employer_rate", 0) or 0)
    emp = _money(payable_base * emp_rate)
    er = _money(payable_base * er_rate)
    if rules.get("round_up") or rules.get("minimum_contribution"):
        minimum = int(rules.get("minimum_contribution", 0) or 0)
        emp = max(emp, minimum)
    return {"employee": emp, "employer": er, "base": payable_base, "tiers": []}


def _no_contribution() -> dict:
    # A fresh dict (and list) each time, exactly like the original inline literals.
    return {"employee": 0, "employer": 0, "base": 0, "tiers": []}


def _no_paye() -> dict:
    return {"gross_tax": 0, "personal_relief": 0, "insurance_relief": 0, "paye": 0, "bands": []}
