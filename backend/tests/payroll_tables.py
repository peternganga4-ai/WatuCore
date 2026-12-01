"""Synthetic statutory tables for payroll ENGINE tests.

These numbers are invented, round and easy to verify by hand. They are NOT
Kenyan PAYE/NSSF/SHIF/AHL rates and must never be used as such. The tests
verify the engine's arithmetic rules (band slicing, tier caps, reliefs,
rounding, pre-tax ordering), which stay true whatever the law's figures are.
Real statutory tables need their own tests once verified against KRA/NSSF/SHA.
"""

from types import SimpleNamespace

PAYE_RULES = {
    "bands": [
        {"up_to": 10000, "rate": 0.10},
        {"up_to": 30000, "rate": 0.20},
        {"up_to": None, "rate": 0.30},
    ],
    "personal_relief": 1000,
    "pre_tax_deductions": ["NSSF"],
}

TIERED_RULES = {
    "tiers": [
        {"up_to": 5000, "employee": 0.06, "employer": 0.06},
        {"up_to": 20000, "employee": 0.06, "employer": 0.03},
    ],
    "max_base": 20000,
}


def scheme(rules: dict, employee_rate=None, employer_rate=None, version="test-v1"):
    """A stand-in for StatutoryScheme carrying only what the engine reads."""
    return SimpleNamespace(rules=rules, employee_rate=employee_rate,
                           employer_rate=employer_rate, version=version)
