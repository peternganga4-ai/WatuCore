"""Demo statutory tables (illustrative only; verify before real payroll)."""

from datetime import date


# Each entry is one versioned row in `statutory_schemes`.
DEMO_STATUTORY_TABLES = [
    {
        "code": "PAYE",
        "name": "PAYE (Pay As You Earn)",
        "method": "progressive",
        "effective_from": date(2024, 7, 1),
        "notes": "Progressive monthly bands with personal relief.",
        "rules": {
            "bands": [
                {"up_to": 24000, "rate": 0.10},
                {"up_to": 32333, "rate": 0.25},
                {"up_to": 500000, "rate": 0.30},
                {"up_to": 800000, "rate": 0.325},
                {"up_to": None, "rate": 0.35},
            ],
            "personal_relief": 2400,
            "insurance_relief_rate": 0.15,
            "insurance_relief_cap": 5000,
            "pre_tax_deductions": ["NSSF"],
            "illustrative": True,
        },
        "source_reference": "DEMO DATA ONLY — replace with current KRA PAYE schedule",
    },
    {
        "code": "NSSF",
        "name": "NSSF (National Social Security Fund)",
        "method": "capped_rate",
        "effective_from": date(2024, 7, 1),
        "notes": "Tier I & II contributions on pensionable pay.",
        "rules": {
            "tiers": [
                {"up_to": 8000, "employee": 0.06, "employer": 0.06},
                {"up_to": 72000, "employee": 0.06, "employer": 0.06},
            ],
            "max_base": 72000,
            "illustrative": True,
        },
        "source_reference": "DEMO DATA ONLY — replace with current NSSF schedule",
    },
    {
        "code": "SHA",
        "name": "SHA (Social Health Authority)",
        "method": "capped_rate",
        "employee_rate": 0.0275,
        "employer_rate": 0.0275,
        "effective_from": date(2024, 10, 1),
        "notes": "Percentage of gross salary.",
        "rules": {"illustrative": True, "min_base": 0},
        "source_reference": "DEMO DATA ONLY — replace with current SHA schedule",
    },
    {
        "code": "AHL",
        "name": "AHL (Affordable Housing Levy)",
        "method": "capped_rate",
        "employee_rate": 0.015,
        "employer_rate": 0.015,
        "effective_from": date(2024, 7, 1),
        "notes": "Percentage of gross salary, employee and employer.",
        "rules": {"illustrative": True},
        "source_reference": "DEMO DATA ONLY — replace with current AHL schedule",
    },
]
