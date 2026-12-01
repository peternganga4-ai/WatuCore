"""Who is paid for a period, and unchanged pay for eligible staff (HW-04)."""

from app.extensions import db
from app.models import Employee, Payslip, PayrollComponent
from app.services import payroll_engine
from tests.payroll_helpers import END, create_run, payroll_company


def _paid_numbers(app, run_id):
    with app.app_context():
        slips = db.session.query(Payslip).filter_by(payroll_run_id=run_id).all()
        return sorted(slip.employee.employee_number for slip in slips)


def test_run_follows_employment_dates(app, client):
    tokens = payroll_company(app)
    run_id = create_run(client[0], tokens["hr_manager"]).get_json()["id"]
    # Future joiner and past leaver excluded; the mid-period leaver still gets this period's pay.
    assert _paid_numbers(app, run_id) == ["CURRENT-tenant-a", "MIDLEAVER-tenant-a"]


def test_eligible_employees_are_calculated_exactly_as_before(app, client):
    tokens = payroll_company(app)
    run_id = create_run(client[0], tokens["hr_manager"]).get_json()["id"]
    with app.app_context():
        employee = db.session.query(Employee).filter_by(employee_number="CURRENT-tenant-a").one()
        slip = db.session.query(Payslip).filter_by(payroll_run_id=run_id,
                                                   employee_id=employee.id).one()
        components = db.session.query(PayrollComponent).filter_by(
            organisation_id=employee.organisation_id, enabled=True).all()
        expected = payroll_engine.compute_employee_payslip(
            employee, pay_date=slip.run.pay_date or END, organisation_id=employee.organisation_id,
            components=components, employee_components=[])
        assert (slip.gross, slip.net) == (expected["gross"], expected["net"])
