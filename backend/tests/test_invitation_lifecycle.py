"""Invitation expiry (24 h UTC), single use, account-state checks, no manipulation."""

from datetime import timedelta

from app.extensions import db
from app.models import EmailVerificationToken, User
from app.utils.dates import naive_utcnow
from tests.helpers import bearer
from tests.invite_helpers import employee_in_department, invite

ACTIVATE = "/api/v1/auth/activate-invitation"
PASSWORD = "Invitee#2026"


def _activate(test_client, token, **extra):
    return test_client.post(ACTIVATE, json={"token": token, "password": PASSWORD, **extra})


def _invite_token(app, client, outbox, email="invitee@example.test", **extra):
    assert invite(client[0], client[1], email, **extra).status_code == 201
    return outbox[email]


def test_invitation_expires_after_24_hours_whatever_the_email_setting(app, client, outbox):
    app.config["EMAIL_VERIFICATION_HOURS"] = 72  # must not lengthen invitations
    _invite_token(app, client, outbox)
    with app.app_context():
        record = db.session.query(EmailVerificationToken).filter_by(purpose="invite").one()
        lifetime = record.expires_at.replace(tzinfo=None) - naive_utcnow()
        assert timedelta(hours=23, minutes=58) < lifetime <= timedelta(hours=24)


def test_activation_works_before_expiry_and_is_refused_after(app, client, outbox):
    token = _invite_token(app, client, outbox)
    with app.app_context():
        record = db.session.query(EmailVerificationToken).filter_by(purpose="invite").one()
        record.expires_at = naive_utcnow() - timedelta(seconds=1)  # 24 hours have passed
        db.session.commit()
    expired = _activate(client[0], token)
    assert expired.status_code == 401 and "expired" in expired.get_json()["message"]
    fresh = _invite_token(app, client, outbox, email="second@example.test")
    assert _activate(client[0], fresh).status_code == 200


def test_tokens_are_single_use_and_unknown_tokens_are_refused(app, client, outbox):
    token = _invite_token(app, client, outbox)
    assert _activate(client[0], token).status_code == 200
    reused = _activate(client[0], token)
    assert reused.status_code == 401 and "already been used" in reused.get_json()["message"]
    assert _activate(client[0], "x" * 43).status_code == 401


def test_a_deactivated_invitee_cannot_use_a_leftover_link(app, client, outbox):
    test_client, access, _ = client
    token = _invite_token(app, client, outbox)
    with app.app_context():
        user_id = db.session.query(User).filter_by(email="invitee@example.test").one().id
    deactivated = test_client.delete(f"/api/v1/admin/users/{user_id}", headers=bearer(access))
    assert deactivated.status_code == 200
    assert _activate(test_client, token).status_code == 401
    with app.app_context():
        assert db.session.get(User, user_id).status == "Inactive"


def test_activation_cannot_change_role_or_employee_link(app, client, outbox):
    employee_id = employee_in_department(app, "ACT-1")
    other = employee_in_department(app, "ACT-2")
    token = _invite_token(app, client, outbox, email="act-1@example.test", employeeRef=employee_id)
    response = _activate(client[0], token, role="company_admin", employeeRef=other,
                         organisationId=999)
    assert response.status_code == 200
    with app.app_context():
        user = db.session.query(User).filter_by(email="act-1@example.test").one()
        assert (user.role, user.employee_id) == ("employee", employee_id)
