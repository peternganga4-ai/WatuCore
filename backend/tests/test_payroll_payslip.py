"""Payroll engine end to end: scheme versioning and one complete payslip (synthetic tables)."""

from datetime import date

from app.extensions import db
from app.models import Employee, Organisation, StatutoryScheme
from app.models.payroll import PayrollComponent
from app.services.payroll_engine import compute_employee_payslip, resolve_scheme
from tests.payroll_tables import PAYE_RULES, TIERED_RULES

FLAT_TEN_PERCENT = {"bands": [{"up_to": None, "rate": 0.10}]}


def _add_scheme(org_id, code, version, effective_from, rules=None, **extra):
    db.session.add(StatutoryScheme(organisation_id=org_id, code=code, name=f"Test {code}",
                                   version=version, effective_from=effective_from,
                                   rules=rules or {}, **extra))


def test_scheme_resolution_prefers_tenant_version_in_force_on_pay_date(app):
    # A historic payslip must be recomputed with the rules in force on its pay date.
    with app.app_context():
        org = Organisation(name="Payroll Co", slug="payroll-co")
        db.session.add(org)
        db.session.flush()
        _add_scheme(None, "PAYE", "platform", date(2020, 1, 1), FLAT_TEN_PERCENT)
        _add_scheme(org.id, "PAYE", "v1", date(2021, 1, 1), FLAT_TEN_PERCENT,
                    effective_to=date(2023, 12, 31))
        _add_scheme(org.id, "PAYE", "v2", date(2024, 1, 1), PAYE_RULES)
        db.session.commit()
        assert resolve_scheme("PAYE", date(2020, 6, 1), org.id).version == "platform"
        assert resolve_scheme("PAYE", date(2023, 6, 1), org.id).version == "v1"
        assert resolve_scheme("PAYE", date(2025, 6, 1), org.id).version == "v2"
        assert resolve_scheme("PAYE", date(2019, 6, 1), org.id) is None


def test_complete_payslip_applies_pre_tax_deductions_before_paye(app):
    with app.app_context():
        org = Organisation(name="Payroll Co", slug="payroll-co")
        db.session.add(org)
        db.session.flush()
        start = date(2020, 1, 1)
        _add_scheme(org.id, "PAYE", "v1", start, PAYE_RULES)
        _add_scheme(org.id, "NSSF", "v1", start, TIERED_RULES)
        _add_scheme(org.id, "SHA", "v1", start, employee_rate=0.02)
        _add_scheme(org.id, "AHL", "v1", start, employee_rate=0.01, employer_rate=0.01)
        employee = Employee(organisation_id=org.id, employee_number="PAY-001",
                            first_name="Pay", last_name="Test", email="pay@example.test",
                            basic_salary=40000, allowances=10000)
        welfare = PayrollComponent(organisation_id=org.id, name="Welfare", code="WELFARE",
                                   kind="deduction", calculation="fixed", amount=500)
        db.session.add_all([employee, welfare])
        db.session.commit()
        result = compute_employee_payslip(employee, pay_date=date(2025, 6, 28),
                                          organisation_id=org.id, components=[welfare])

    assert result["gross"] == 50000
    assert (result["nssf"], result["employer_nssf"]) == (1200, 750)
    assert (result["sha"], result["employer_sha"]) == (1000, 0)
    assert (result["ahl"], result["employer_ahl"]) == (500, 500)
    # Only NSSF is configured as pre-tax: 50,000 − 1,200 = 48,800 taxable.
    assert result["taxable_pay"] == 48800
    # 1,000 + 4,000 + 18,800 × 30% (5,640) = 10,640 gross tax, less 1,000 relief.
    assert result["paye"] == 9640
    assert result["other"] == 500
    assert result["deductions"] == 9640 + 1200 + 1000 + 500 + 500
    assert result["net"] == 50000 - result["deductions"]
    # Employer cost is gross pay plus employer-side contributions only.
    assert result["employer_cost"] == 50000 + 750 + 0 + 500
    assert set(result["scheme_snapshot"]) == {"PAYE", "NSSF", "SHA", "AHL"}
