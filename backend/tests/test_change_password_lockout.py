"""Wrong current passwords on change-password count toward the lockout."""

import logging

from app.extensions import db
from app.models import AuditLog, User
from tests.helpers import TEST_PASSWORD, bearer

URL = "/api/v1/auth/change-password"
NEW = "BrandNew#Pass2026"


def _change(test_client, token, current):
    return test_client.post(URL, headers=bearer(token),
                            json={"currentPassword": current, "newPassword": NEW})


def test_wrong_current_password_is_a_field_error_and_is_counted(client):
    test_client, access, _ = client
    response = _change(test_client, access, "Wrong#Guess123")
    # 422 (form error), not 401, which the frontend would treat as an expired session.
    assert response.status_code == 422
    assert response.get_json()["errors"]["currentPassword"]
    with test_client.application.app_context():
        user = db.session.query(User).filter_by(email="admin-a@example.test").one()
        assert user.failed_login_count == 1


def test_repeated_wrong_guesses_lock_the_account_even_for_the_right_password(client, caplog):
    test_client, access, _ = client
    test_client.application.config["LOGIN_RATE_LIMIT"] = 3
    with caplog.at_level(logging.WARNING):
        for _ in range(3):
            assert _change(test_client, access, "Wrong#Guess123").status_code == 422
    locked = _change(test_client, access, TEST_PASSWORD)
    assert locked.status_code == 429
    login = test_client.post("/api/v1/auth/login", json={"email": "admin-a@example.test",
                                                        "password": TEST_PASSWORD})
    assert login.status_code == 429
    with test_client.application.app_context():
        assert db.session.query(AuditLog).filter_by(action="auth.account_locked").count() == 1
    # The operations log line carries the user id only: no email, no password.
    lines = [r.getMessage() for r in caplog.records if "security_event" in r.getMessage()]
    assert lines and all("@" not in line and "Wrong#" not in line for line in lines)


def test_a_normal_password_change_still_works_and_clears_the_counter(client):
    test_client, access, _ = client
    _change(test_client, access, "Wrong#Guess123")
    assert _change(test_client, access, TEST_PASSWORD).status_code == 200
    with test_client.application.app_context():
        user = db.session.query(User).filter_by(email="admin-a@example.test").one()
        assert user.failed_login_count == 0
