"""Sign-up and staff forms never reveal which emails have accounts (E-01, E-03)."""

import pytest

from app.extensions import db
from app.models import AuditLog, Organisation, User
from app.services import account_emails
from app.services.auth_service import account_email
from app.services.security_events import EMAIL_UNAVAILABLE
from tests.helpers import add_user, bearer, tenant

SIGNUP = {"companyName": "Probe Co", "fullName": "Probe Person", "password": "Watucore#2026"}


@pytest.fixture()
def sent(monkeypatch):
    outbox = []
    capture = lambda to, subject, body: outbox.append((to, subject, body))  # noqa: E731
    monkeypatch.setattr(account_emails, "send_email", capture)
    monkeypatch.setattr(account_email, "send_email", capture)  # where it is looked up
    return outbox


def _signup(test_client, email):
    return test_client.post("/api/v1/auth/register", json={**SIGNUP, "email": email})


def test_new_and_registered_emails_get_identical_replies_in_production(client, sent):
    test_client = client[0]
    test_client.application.config["TESTING"] = False  # production behaviour: no dev token
    with test_client.application.app_context():
        before = (db.session.query(Organisation).count(), db.session.query(User).count())
    fresh = _signup(test_client, "brand-new@example.test")
    taken = _signup(test_client, "admin-a@example.test")
    assert fresh.status_code == taken.status_code == 201
    body = lambda r: {**r.get_json(), "email": None}  # noqa: E731 - email echoes the input
    assert body(fresh) == body(taken) and "verificationToken" not in fresh.get_json()
    with test_client.application.app_context():
        after = (db.session.query(Organisation).count(), db.session.query(User).count())
        assert after == (before[0] + 1, before[1] + 1)  # nothing created for the taken email
        event = db.session.query(AuditLog).filter_by(action="auth.signup_existing_email").one()
        assert "Watucore#2026" not in (event.summary or "")
    assert [to for to, subject, _ in sent if "already have" in subject] == ["admin-a@example.test"]


def test_development_still_gets_a_token_for_genuinely_new_signups(client, sent):
    response = _signup(client[0], "dev-signup@example.test")
    assert response.status_code == 201 and response.get_json()["verificationToken"]


def test_staff_forms_use_one_neutral_message_and_audit_the_attempt(client):
    test_client, access, _ = client
    with test_client.application.app_context():
        add_user(tenant("tenant-b"), "other-tenant@example.test", "employee")
        db.session.commit()
    invite = test_client.post("/api/v1/admin/users", headers=bearer(access), json={
        # company_admin: the one role a company admin can currently grant (known role-delegation
        # bug, tracked separately); the email check is what is under test here.
        "name": "Probe", "email": "other-tenant@example.test", "role": "company_admin"})
    employee = test_client.post("/api/v1/employees", headers=bearer(access), json={
        "firstName": "Probe", "lastName": "Person", "email": "other-tenant@example.test"})
    assert invite.status_code == 409 and invite.get_json()["message"] == EMAIL_UNAVAILABLE
    assert employee.status_code == 422
    assert employee.get_json()["errors"]["email"] == [EMAIL_UNAVAILABLE]
    with test_client.application.app_context():
        assert db.session.query(AuditLog).filter_by(action="user.email_unavailable").count() == 2
