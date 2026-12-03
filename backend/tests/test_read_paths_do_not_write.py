"""Stage 4 fixes: GET requests must not create business rows, and platform accounts
get a clear 4xx instead of a crash on tenant-only views."""

from datetime import date

from app.extensions import db
from app.models import DocumentCategory, Employee, LeaveBalance, User
from app.services.bootstrap_service import seed_org_defaults
from app.services.employee_service import _seed_leave_balances
from app.services.leave_service.types import current_leave_year
from tests.helpers import bearer, tenant, token_for
from tests.leave_helpers import apply, leave_company, weekday


def _balance_rows(app):
    with app.app_context():
        return db.session.query(LeaveBalance).count()


def _platform_token(app):
    with app.app_context():
        user = User(name="Platform", email="platform@example.test", role="super_admin",
                    is_active=True, status="Active", email_verified=True)
        user.set_password("x" * 16)
        db.session.add(user)
        db.session.commit()
        return token_for(user)


def test_reading_balances_never_creates_rows_for_any_year(app, client):
    c, _, _ = client
    tokens = leave_company(app)
    before = _balance_rows(app)
    year = current_leave_year()
    assert c.get("/api/v1/leave-balances?year=1999",
                 headers=bearer(tokens["employee"])).status_code == 422
    for url in ("/api/v1/leave-balances", f"/api/v1/leave-balances?year={year - 1}",
                f"/api/v1/leave-balances?year={year + 1}"):
        res = c.get(url, headers=bearer(tokens["employee"]))
        assert res.status_code == 200
        annual = next(b for b in res.get_json() if b["type"] == "Annual")
        assert annual["entitled"] == 21 and annual["remaining"] == 21
    res = c.get(f"/api/v1/employees/{tokens['employee_emp']}/leave-balances?year={year + 1}",
                headers=bearer(tokens["hr_manager"]))
    assert res.status_code == 200
    assert _balance_rows(app) == before


def test_applying_for_leave_still_creates_and_tracks_the_balance(app, client):
    c, _, _ = client
    tokens = leave_company(app)
    start = weekday(2)
    assert apply(c, tokens["employee"], start, start).status_code == 201
    year_rows = c.get(f"/api/v1/leave-balances?year={start.year}",
                      headers=bearer(tokens["employee"])).get_json()
    annual = next(b for b in year_rows if b["type"] == "Annual")
    assert annual["pending"] == 1 and annual["remaining"] == 20


def test_backdated_hire_gets_current_year_balances(app, client):
    tokens = leave_company(app)
    with app.app_context():
        emp = db.session.get(Employee, tokens["employee_emp"])
        db.session.query(LeaveBalance).filter_by(employee_id=emp.id).delete()
        emp.joining_date = date(2021, 3, 1)
        _seed_leave_balances(emp.organisation_id, emp)
        years = {b.leave_year for b in db.session.query(LeaveBalance).filter_by(employee_id=emp.id)}
        assert years == {current_leave_year()}


def test_platform_account_gets_4xx_not_500_on_attendance_rate(app, client):
    c, _, _ = client
    res = c.get("/api/v1/attendance/rate", headers=bearer(_platform_token(app)))
    assert res.status_code == 422


def test_listing_categories_never_writes(app, client):
    c, admin_a, _ = client
    res = c.get("/api/v1/document-categories", headers=bearer(_platform_token(app)))
    assert res.status_code == 200 and res.get_json() == []
    assert c.get("/api/v1/document-categories", headers=bearer(admin_a)).status_code == 200
    with app.app_context():
        assert db.session.query(DocumentCategory).count() == 0


def test_new_organisation_defaults_include_document_categories(app, client):
    with app.app_context():
        org = tenant()
        seed_org_defaults(org)
        seed_org_defaults(org)  # idempotent
        names = {row.name for row in db.session.query(DocumentCategory).filter_by(
            organisation_id=org.id)}
        assert {"Contract", "Certificate", "Other"} <= names and len(names) == 6
