"""Resending an invitation: new token, old one dead, association kept, admins only."""

import pytest

from app.extensions import db
from app.models import AuditLog, User
from tests.helpers import add_user, bearer, tenant, token_for
from tests.invite_helpers import employee_in_department, invite

PASSWORD = "Invitee#2026"


def _resend(test_client, token, user_id):
    return test_client.post(f"/api/v1/admin/users/{user_id}/resend-invitation",
                            headers=bearer(token))


def _activate(test_client, token):
    return test_client.post("/api/v1/auth/activate-invitation",
                            json={"token": token, "password": PASSWORD})


def _pending(app, client, outbox, email="pend-1@example.test", **extra):
    assert invite(client[0], client[1], email, **extra).status_code == 201
    with app.app_context():
        return db.session.query(User).filter_by(email=email).one().id, outbox[email]


def test_resend_replaces_the_token_and_keeps_role_and_employee(app, client, outbox):
    test_client, access, _ = client
    employee_id = employee_in_department(app, "PEND-1")
    user_id, old_token = _pending(app, client, outbox, role="dept_manager", employeeRef=employee_id)
    assert _resend(test_client, access, user_id).status_code == 200
    new_token = outbox["pend-1@example.test"]
    assert new_token != old_token
    old = _activate(test_client, old_token)
    assert old.status_code == 401 and "already been used" in old.get_json()["message"]
    assert _activate(test_client, new_token).status_code == 200
    with app.app_context():
        user = db.session.get(User, user_id)
        assert (user.role, user.employee_id, user.status) == ("dept_manager", employee_id, "Active")
        entry = db.session.query(AuditLog).filter_by(action="user.invitation_resent").one()
        assert new_token not in entry.summary and old_token not in entry.summary


def test_only_pending_invitations_can_be_resent(app, client, outbox):
    test_client, access, _ = client
    user_id, token = _pending(app, client, outbox)
    assert _activate(test_client, token).status_code == 200
    assert _resend(test_client, access, user_id).status_code == 409
    with app.app_context():
        admin_id = db.session.query(User).filter_by(email="admin-a@example.test").one().id
    assert _resend(test_client, access, admin_id).status_code == 409  # never invited


@pytest.mark.parametrize("role", ["hr_manager", "dept_manager", "payroll_officer", "employee"])
def test_non_admins_cannot_resend(app, client, outbox, role):
    user_id, _ = _pending(app, client, outbox)
    with app.app_context():
        actor = add_user(tenant(), f"{role}@example.test", role)
        db.session.commit()
        token = token_for(actor)
    assert _resend(client[0], token, user_id).status_code == 403


def test_other_tenants_cannot_resend(app, client, outbox):
    user_id, _ = _pending(app, client, outbox)
    with app.app_context():
        outsider = add_user(tenant("tenant-b"), "outsider@example.test", "company_admin")
        db.session.commit()
        token = token_for(outsider)
    assert _resend(client[0], token, user_id).status_code == 404
