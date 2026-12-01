"""Login brute-force, enumeration and IP-spoofing protections."""

from datetime import timedelta

from app.extensions import db
from app.models import AuditLog, User
from app.services import login_protection
from app.utils.dates import naive_utcnow
from tests.helpers import TEST_PASSWORD

EMAIL = "admin-a@example.test"
WRONG = "Wrong#Guess123"


def _login(test_client, password, email=EMAIL, **kwargs):
    return test_client.post("/api/v1/auth/login", json={"email": email, "password": password},
                            **kwargs)


def _lock(test_client):
    test_client.application.config["LOGIN_RATE_LIMIT"] = 3
    for _ in range(3):
        assert _login(test_client, WRONG).status_code == 401


def test_locked_account_answers_right_and_wrong_passwords_identically(client):
    test_client = client[0]
    _lock(test_client)
    wrong, right = _login(test_client, WRONG), _login(test_client, TEST_PASSWORD)
    # Before the fix the correct password got a different reply, revealing it.
    assert wrong.status_code == right.status_code == 429
    assert wrong.get_json() == right.get_json()


def test_attempts_while_locked_do_not_extend_the_lock(client):
    test_client = client[0]
    _lock(test_client)
    with test_client.application.app_context():
        locked_until = db.session.query(User).filter_by(email=EMAIL).one().locked_until
    _login(test_client, WRONG)
    _login(test_client, TEST_PASSWORD)
    with test_client.application.app_context():
        assert db.session.query(User).filter_by(email=EMAIL).one().locked_until == locked_until


def test_login_works_again_once_the_lock_expires(client):
    test_client = client[0]
    _lock(test_client)
    with test_client.application.app_context():
        user = db.session.query(User).filter_by(email=EMAIL).one()
        user.locked_until = naive_utcnow() - timedelta(seconds=1)
        db.session.commit()
    assert _login(test_client, TEST_PASSWORD).status_code == 200


def test_unknown_emails_and_oversized_passwords_still_spend_bcrypt_time(client, monkeypatch):
    # Asserting the hash check runs (rather than timing it) keeps the test reliable.
    calls = []
    original = login_protection.bcrypt.check_password_hash
    monkeypatch.setattr(login_protection.bcrypt, "check_password_hash",
                        lambda hashed, raw: calls.append(raw) or original(hashed, raw))
    test_client = client[0]
    assert _login(test_client, WRONG, email="nobody@example.test").status_code == 401
    assert _login(test_client, "A!" + "a" * 100).status_code == 401
    assert len(calls) == 2


def test_spoofed_forwarded_for_header_is_not_recorded(client):
    test_client = client[0]
    spoofed = "203.0.113.66"
    response = _login(test_client, TEST_PASSWORD, headers={"X-Forwarded-For": spoofed})
    assert response.status_code == 200
    with test_client.application.app_context():
        user = db.session.query(User).filter_by(email=EMAIL).one()
        logged = [row.ip_address for row in db.session.query(AuditLog).all()]
        assert user.last_login_ip != spoofed and spoofed not in logged
