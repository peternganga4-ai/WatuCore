"""Invitation activation keeps the invited role; /admin/roles and role-change audit."""

from app.extensions import db
from app.models import AuditLog, User
from app.services import auth_service
from tests.helpers import add_user, bearer, tenant

TENANT_ROLES = {"company_admin", "hr_manager", "payroll_officer", "dept_manager", "employee"}


def test_activation_cannot_change_the_invited_role(app, client, monkeypatch):
    test_client, access, _ = client
    sent = {}
    monkeypatch.setattr(auth_service, "send_account_email",
                        lambda email, token, name, purpose="verify_email": sent.update(token=token))
    test_client.post("/api/v1/admin/users", headers=bearer(access), json={
        "name": "Invitee", "email": "invitee@example.test", "role": "employee"})
    activation = test_client.post("/api/v1/auth/activate-invitation", json={
        "token": sent["token"], "password": "Invitee#2026", "role": "company_admin"})
    assert activation.status_code == 200
    with app.app_context():
        invitee = db.session.query(User).filter_by(email="invitee@example.test").one()
        assert invitee.role == "employee"


def test_roles_endpoint_reports_what_the_caller_may_assign_and_changes_are_audited(app, client):
    test_client, access, _ = client
    roles = test_client.get("/api/v1/admin/roles", headers=bearer(access)).get_json()
    assignable = {role["key"] for role in roles if role["assignable"]}
    assert assignable == TENANT_ROLES and "super_admin" not in assignable
    with app.app_context():
        staff = add_user(tenant(), "staff@example.test", "employee")
        db.session.commit()
        staff_id = staff.id
    test_client.patch(f"/api/v1/admin/users/{staff_id}", headers=bearer(access),
                      json={"role": "company_admin"})
    with app.app_context():
        entry = db.session.query(AuditLog).filter_by(action="user.role_changed").one()
        assert "employee to company_admin" in entry.summary


def test_delegation_matrix_invariants_for_every_role_pair():
    from app.core.permissions import Role
    from app.core.role_delegation import can_assign_role

    for actor in Role.values():
        # super_admin is created only by protected seed/CLI operations, never via the API.
        assert not can_assign_role(actor, Role.SUPER_ADMIN.value), actor
        allowed = {target for target in Role.values() if can_assign_role(actor, target)}
        if actor in (Role.COMPANY_ADMIN.value, Role.SUPER_ADMIN.value):
            assert allowed == TENANT_ROLES, actor
        else:
            assert allowed == set(), actor
