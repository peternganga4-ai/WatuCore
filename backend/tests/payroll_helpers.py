"""Shared setup for payroll workflow tests (throwaway in-memory database only)."""

from datetime import date, timedelta

from app.extensions import db
from app.models import StatutoryScheme
from app.services.bootstrap_service import seed_org_defaults
from app.services.payroll_service import parse_period
from tests.helpers import add_employee, add_user, bearer, tenant, token_for

PERIOD = date.today().strftime("%Y-%m")
START, END, _ = parse_period(PERIOD)


def verify_tables(org):
    """Stand-in for a company that has loaded checked statutory tables: the seeded
    figures without the demo marker. Test fixture only, not real Kenyan rates."""
    for scheme in db.session.query(StatutoryScheme).filter_by(organisation_id=org.id):
        scheme.rules = {k: v for k, v in (scheme.rules or {}).items() if k != "illustrative"}


def payroll_company(app, slug="tenant-a", roles=("hr_manager", "company_admin", "payroll_officer")):
    """A tenant with demo statutory schemes, one login per role and four employees:
    CURRENT (employed), FUTURE (joins after the period), MIDLEAVER (left mid-period),
    PASTLEAVER (left before the period). Returns {role: token}."""
    with app.app_context():
        org = tenant(slug)
        seed_org_defaults(org)
        verify_tables(org)
        long_ago = START - timedelta(days=400)
        add_employee(org, f"CURRENT-{slug}", joining_date=long_ago, basic_salary=60000)
        add_employee(org, f"FUTURE-{slug}", joining_date=END + timedelta(days=1),
                     basic_salary=60000)
        add_employee(org, f"MIDLEAVER-{slug}", joining_date=long_ago, basic_salary=60000,
                     is_active=False, status="Deactivated", exit_date=START + timedelta(days=9))
        add_employee(org, f"PASTLEAVER-{slug}", joining_date=long_ago, basic_salary=60000,
                     is_active=False, status="Deactivated", exit_date=START - timedelta(days=1))
        users = {role: add_user(org, f"{role}-{slug}@pay.test", role) for role in roles}
        db.session.commit()  # ids exist before tokens are issued
        return {role: token_for(user) for role, user in users.items()}


def create_run(test_client, token):
    return test_client.post("/api/v1/payroll/runs", headers=bearer(token), json={"period": PERIOD})


def set_status(test_client, token, run_id, status):
    return test_client.patch(f"/api/v1/payroll/runs/{run_id}", headers=bearer(token),
                             json={"status": status})


def approve(test_client, token, run_id):
    return test_client.post(f"/api/v1/payroll/runs/{run_id}/approve", headers=bearer(token))
