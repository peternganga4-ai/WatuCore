"""Invitation delivery is reported honestly, fails safely and is throttled."""

import smtplib

from app.extensions import db
from app.models import AuditLog, User
from tests.helpers import bearer
from tests.invite_helpers import invite

EMAIL = "deliver@example.test"


class FakeSMTP:
    """Records messages instead of talking to a mail server."""
    sent = []

    def __init__(self, host, port, timeout=None):
        self.host = host

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def starttls(self):
        pass

    def login(self, user, password):
        pass

    def send_message(self, message):
        FakeSMTP.sent.append(message)


class BrokenSMTP(FakeSMTP):
    def __init__(self, host, port, timeout=None):
        raise OSError("connection refused")


def _with_mail_server(app, monkeypatch, smtp):
    app.config.update(MAIL_SERVER="smtp.example.test", FRONTEND_URL="https://hr.example.test")
    monkeypatch.setattr(smtplib, "SMTP", smtp)


def _resend(test_client, token, user_id):
    return test_client.post(f"/api/v1/admin/users/{user_id}/resend-invitation",
                            headers=bearer(token))


def _user_id(app):
    with app.app_context():
        user = db.session.query(User).filter_by(email=EMAIL).one_or_none()
        return user.id if user else None


def test_without_a_mail_server_the_response_says_not_emailed(app, client):
    response = invite(client[0], client[1], EMAIL)
    assert response.status_code == 201
    assert response.get_json()["delivery"] == "logged"
    assert "NOT emailed" in response.get_json()["message"]


def test_a_delivered_invitation_uses_the_public_url_and_real_expiry(app, client, monkeypatch):
    FakeSMTP.sent.clear()
    _with_mail_server(app, monkeypatch, FakeSMTP)
    response = invite(client[0], client[1], EMAIL)
    assert response.get_json()["delivery"] == "sent"
    body = FakeSMTP.sent[-1].get_content()
    assert "https://hr.example.test/activate-invitation?token=" in body
    assert "localhost" not in body and "expires in 24 hours" in body


def test_provider_failure_returns_502_and_creates_no_account(app, client, monkeypatch):
    _with_mail_server(app, monkeypatch, BrokenSMTP)
    response = invite(client[0], client[1], EMAIL)
    assert response.status_code == 502 and _user_id(app) is None
    with app.app_context():
        assert db.session.query(AuditLog).filter_by(
            action="user.invitation_delivery_failed").count() == 1


def test_provider_failure_on_resend_keeps_the_account_pending(app, client, monkeypatch):
    invite(client[0], client[1], EMAIL)
    _with_mail_server(app, monkeypatch, BrokenSMTP)
    assert _resend(client[0], client[1], _user_id(app)).status_code == 502
    with app.app_context():
        assert db.session.get(User, _user_id(app)).status == "Pending Verification"


def test_resends_are_throttled_per_account(app, client):
    invite(client[0], client[1], EMAIL)
    app.config["INVITATION_RESEND_SECONDS"] = 60
    assert _resend(client[0], client[1], _user_id(app)).status_code == 429
    app.config["INVITATION_RESEND_SECONDS"] = 0
    assert _resend(client[0], client[1], _user_id(app)).status_code == 200
