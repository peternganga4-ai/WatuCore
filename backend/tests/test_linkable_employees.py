"""GET /admin/linkable-employees: tenant-only, unlinked, active, minimal fields."""

import pytest

from app.extensions import db
from app.models import Employee, User
from app.utils.dates import naive_utcnow
from tests.helpers import add_employee, add_user, bearer, tenant, token_for
from tests.invite_helpers import employee_in_department

URL = "/api/v1/admin/linkable-employees"
FIELDS = {"id", "name", "employeeNumber", "email", "department", "departmentId"}


def test_only_this_tenants_active_unlinked_employees_are_listed(app, client):
    test_client, access, employee_b_id = client
    eligible = employee_in_department(app, "OK-1")
    with app.app_context():
        org = tenant()
        linked = add_employee(org, "LINKED-1")
        inactive = add_employee(org, "INACTIVE-1", is_active=False)
        deleted = add_employee(org, "DELETED-1", deleted_at=naive_utcnow())
        add_user(org, "linked-1@example.test", "employee", employee=linked)
        db.session.commit()
        excluded = {linked.id, inactive.id, deleted.id, employee_b_id}
    rows = test_client.get(URL, headers=bearer(access)).get_json()
    ids = {row["id"] for row in rows}
    assert eligible in ids and not ids & excluded
    assert all(set(row) == FIELDS for row in rows)  # no salary, ID numbers or personal data
    row = next(r for r in rows if r["id"] == eligible)
    assert row["departmentId"] and row["email"] == "ok-1@example.test"


@pytest.mark.parametrize("role", ["hr_manager", "dept_manager", "payroll_officer", "employee"])
def test_non_admins_cannot_list_linkable_employees(app, client, role):
    with app.app_context():
        actor = add_user(tenant(), f"{role}@example.test", role)
        db.session.commit()
        token = token_for(actor)
    assert client[0].get(URL, headers=bearer(token)).status_code == 403


def test_super_admin_without_organisation_is_refused(app, client):
    with app.app_context():
        platform = User(name="Platform", email="platform@example.test", role="super_admin",
                        is_active=True, status="Active", email_verified=True)
        platform.set_password("Platform#2026")
        db.session.add(platform)
        db.session.commit()
        token = token_for(platform)
        assert db.session.query(Employee).count() >= 1
    assert client[0].get(URL, headers=bearer(token)).status_code == 403
