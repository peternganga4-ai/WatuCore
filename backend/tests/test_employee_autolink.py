"""Invite-first onboarding: creating the employee links the waiting login."""

from app.extensions import db
from app.models import AuditLog, Employee, User
from app.services.security_events import EMAIL_UNAVAILABLE
from tests.helpers import add_user, bearer, tenant
from tests.invite_helpers import invite


def _create_employee(test_client, token, email, first="Dana"):
    return test_client.post("/api/v1/employees", headers=bearer(token),
                            json={"firstName": first, "lastName": "Onboard", "email": email})


def test_creating_the_employee_links_an_invited_login_with_the_same_email(app, client, outbox):
    test_client, access, _ = client
    assert invite(test_client, access, "dana@example.test").status_code == 201
    created = _create_employee(test_client, access, "Dana@Example.test")
    assert created.status_code == 201
    with app.app_context():
        login = db.session.query(User).filter_by(email="dana@example.test").one()
        employee = db.session.query(Employee).filter_by(id=created.get_json()["id"]).one()
        assert login.employee_id == employee.id
        assert db.session.query(AuditLog).filter_by(action="user.employee_auto_linked").count() == 1


def test_no_auto_link_across_tenants_and_the_reply_stays_neutral(app, client):
    test_client, access, _ = client
    with app.app_context():
        add_user(tenant("tenant-b"), "elsewhere@example.test", "employee")
        db.session.commit()
    response = _create_employee(test_client, access, "elsewhere@example.test")
    assert response.status_code == 422
    assert response.get_json()["errors"]["email"] == [EMAIL_UNAVAILABLE]
    with app.app_context():
        elsewhere = db.session.query(User).filter_by(email="elsewhere@example.test").one()
        assert elsewhere.employee_id is None
        assert db.session.query(AuditLog).filter_by(action="user.employee_auto_linked").count() == 0


def test_employee_without_a_matching_login_is_created_unlinked(app, client):
    test_client, access, _ = client
    response = _create_employee(test_client, access, "nobody-yet@example.test", first="Nia")
    assert response.status_code == 201
    with app.app_context():
        assert db.session.query(AuditLog).filter_by(action="user.employee_auto_linked").count() == 0
