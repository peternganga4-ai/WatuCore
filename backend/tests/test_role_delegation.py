"""Role delegation matrix through the real API."""

import pytest

from app.extensions import db
from app.models import Department, User
from tests.helpers import add_employee, add_user, bearer, tenant, token_for

TENANT_ROLES = ["company_admin", "hr_manager", "payroll_officer", "dept_manager", "employee"]


def _managed_employee(app, number="LINK-1"):
    """An employee in a department, so a department manager can be linked to them."""
    with app.app_context():
        org = tenant()
        dept = Department(organisation_id=org.id, name=f"Dept {number}")
        db.session.add(dept)
        db.session.flush()
        employee_id = add_employee(org, number, department_id=dept.id).id
        db.session.commit()
        return employee_id


def _invite(test_client, token, role, email, **extra):
    return test_client.post("/api/v1/admin/users", headers=bearer(token),
                            json={"name": "New Person", "email": email, "role": role, **extra})


@pytest.mark.parametrize("role", TENANT_ROLES)
def test_company_admin_can_invite_every_tenant_role(app, client, role):
    test_client, access, _ = client
    extra = {"employeeRef": _managed_employee(app)} if role == "dept_manager" else {}
    # A linked invite must use the employee record's own email.
    email = "link-1@example.test" if extra else f"{role}@example.test"
    response = _invite(test_client, access, role, email, **extra)
    assert response.status_code == 201 and response.get_json()["role"] == role


@pytest.mark.parametrize("role", TENANT_ROLES)
def test_company_admin_can_change_a_user_to_every_tenant_role(app, client, role):
    test_client, access, _ = client
    employee_id = _managed_employee(app)
    with app.app_context():
        staff = add_user(tenant(), "staff@example.test", "employee")
        staff.employee_id = employee_id
        db.session.commit()
        staff_id = staff.id
    response = test_client.patch(f"/api/v1/admin/users/{staff_id}", headers=bearer(access),
                                 json={"role": role})
    assert response.status_code == 200 and response.get_json()["role"] == role


def test_super_admin_is_never_assignable_through_tenant_apis(app, client):
    test_client, access, _ = client
    assert _invite(test_client, access, "super_admin", "sa@example.test").status_code == 403
    with app.app_context():
        staff = add_user(tenant(), "staff@example.test", "employee")
        db.session.commit()
        staff_id = staff.id
    promote = test_client.patch(f"/api/v1/admin/users/{staff_id}", headers=bearer(access),
                                json={"role": "super_admin"})
    assert promote.status_code == 403
    with app.app_context():
        assert db.session.query(User).filter_by(role="super_admin").count() == 0


@pytest.mark.parametrize("role", ["SUPER_ADMIN", " super_admin", "superadmin", "owner", ""])
def test_unknown_or_disguised_roles_are_rejected_with_422(client, role):
    test_client, access, _ = client
    assert _invite(test_client, access, role, "x@example.test").status_code == 422


def test_extra_payload_fields_cannot_change_tenant_or_grant_permissions(app, client):
    test_client, access, _ = client
    with app.app_context():
        other_org = tenant("tenant-b").id
    response = _invite(test_client, access, "employee", "probe@example.test",
                       organisationId=other_org, organisation_id=other_org,
                       permissions=["platform:manage"], is_active=True, status="Active")
    assert response.status_code == 201
    with app.app_context():
        created = db.session.query(User).filter_by(email="probe@example.test").one()
        assert created.organisation_id == tenant().id and created.role == "employee"
        assert created.is_active is False  # still waiting for invitation acceptance


@pytest.mark.parametrize("role", ["hr_manager", "dept_manager", "payroll_officer", "employee"])
def test_non_admin_roles_cannot_invite_assign_or_list_roles(app, client, role):
    test_client = client[0]
    with app.app_context():
        actor = add_user(tenant(), f"actor-{role}@example.test", role)
        target = add_user(tenant(), "target@example.test", "employee")
        db.session.commit()
        token, target_id = token_for(actor), target.id
    assert _invite(test_client, token, "employee", "n@example.test").status_code == 403
    update = test_client.patch(f"/api/v1/admin/users/{target_id}", headers=bearer(token),
                               json={"role": "company_admin"})
    assert update.status_code == 403
    assert test_client.get("/api/v1/admin/roles", headers=bearer(token)).status_code == 403
