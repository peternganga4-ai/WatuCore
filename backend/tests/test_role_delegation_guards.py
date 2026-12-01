"""Self-protection, department links, organisation context, activation and audit."""

from app.extensions import db
from app.models import User
from tests.helpers import add_employee, add_user, bearer, tenant, token_for


def _admin_id(app):
    with app.app_context():
        return db.session.query(User).filter_by(email="admin-a@example.test").one().id


def test_admins_cannot_change_their_own_role_or_deactivate_themselves(app, client):
    test_client, access, _ = client
    me = f"/api/v1/admin/users/{_admin_id(app)}"
    own_role = test_client.patch(me, headers=bearer(access), json={"role": "employee"})
    assert own_role.status_code == 403
    own_status = test_client.patch(me, headers=bearer(access), json={"status": "Inactive"})
    assert own_status.status_code == 403
    assert test_client.delete(me, headers=bearer(access)).status_code == 403


def test_department_manager_requires_a_linked_employee_in_a_department(app, client):
    test_client, access, employee_b_id = client
    with app.app_context():
        no_dept = add_employee(tenant(), "NODEPT-1").id
        db.session.commit()
    url = "/api/v1/admin/users"
    for extra in ({}, {"employeeRef": no_dept}, {"employeeRef": employee_b_id}):
        body = {"name": "Manager", "email": f"m{len(extra)}@example.test",
                "role": "dept_manager", **extra}
        assert test_client.post(url, headers=bearer(access), json=body).status_code == 422, extra
    missing = test_client.post(url, headers=bearer(access), json={
        "name": "Manager", "email": "m9@example.test", "role": "dept_manager"})
    assert "department" in missing.get_json()["message"]  # shown by screens without the field


def test_promoting_an_unlinked_user_to_department_manager_is_refused(app, client):
    test_client, access, _ = client
    with app.app_context():
        staff = add_user(tenant(), "staff@example.test", "employee")
        db.session.commit()
        staff_id = staff.id
    response = test_client.patch(f"/api/v1/admin/users/{staff_id}", headers=bearer(access),
                                 json={"role": "dept_manager"})
    assert response.status_code == 422


def test_super_admin_needs_an_organisation_for_tenant_user_management(app, client):
    test_client = client[0]
    with app.app_context():
        platform = User(name="Platform", email="platform@example.test", role="super_admin",
                        is_active=True, status="Active", email_verified=True)
        platform.set_password("Platform#2026")
        db.session.add(platform)
        db.session.commit()
        token, platform_id = token_for(platform), platform.id
    auth = bearer(token)
    assert test_client.get("/api/v1/admin/users", headers=auth).status_code == 403
    assert test_client.post("/api/v1/admin/users", headers=auth, json={
        "name": "Probe Person", "email": "x@example.test", "role": "employee"}).status_code == 403
    assert test_client.patch(f"/api/v1/admin/users/{platform_id}", headers=auth,
                             json={"name": "Renamed"}).status_code == 403
    with app.app_context():
        assert db.session.query(User).filter(User.organisation_id.is_(None)).count() == 1
