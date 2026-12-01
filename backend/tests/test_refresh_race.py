"""Refresh-token reuse: a 20-second race window for tabs, theft response outside it."""

from datetime import timedelta

from app.extensions import db
from app.models import AuditLog, RefreshToken
from app.services.refresh_cookie import COOKIE_NAME, COOKIE_PATH
from app.utils.dates import naive_utcnow
from tests.helpers import TEST_PASSWORD

CSRF = {"X-Requested-With": "XMLHttpRequest"}
LOGIN = {"email": "admin-a@example.test", "password": TEST_PASSWORD}


def _two_devices(app, client):
    """Device A rotates its cookie; device B is an independent session."""
    tab, other_device = client[0], app.test_client()
    tab.post("/api/v1/auth/login", json=LOGIN)
    other_device.post("/api/v1/auth/login", json=LOGIN)
    old = tab.get_cookie(COOKIE_NAME, path=COOKIE_PATH).value
    assert tab.post("/api/v1/auth/refresh", headers=CSRF).status_code == 200
    return tab, other_device, old


def _present(test_client, token):
    test_client.set_cookie(COOKIE_NAME, token, path=COOKIE_PATH)
    return test_client.post("/api/v1/auth/refresh", headers=CSRF)


def test_reuse_inside_the_race_window_is_refused_without_ending_other_sessions(app, client):
    tab, other_device, old = _two_devices(app, client)
    slower_tab = app.test_client()
    assert _present(slower_tab, old).status_code == 401
    assert other_device.post("/api/v1/auth/refresh", headers=CSRF).status_code == 200
    with app.app_context():
        assert db.session.query(AuditLog).filter_by(action="auth.refresh_token_reuse").count() == 0


def test_reuse_after_the_window_ends_every_session_and_is_logged(app, client):
    tab, other_device, old = _two_devices(app, client)
    with app.app_context():
        record = db.session.query(RefreshToken).filter(RefreshToken.revoked_at.isnot(None)).one()
        record.revoked_at = naive_utcnow() - timedelta(seconds=60)
        db.session.commit()
    attacker = app.test_client()
    response = _present(attacker, old)
    assert response.status_code == 401
    assert "security reasons" in response.get_json()["message"]
    assert other_device.post("/api/v1/auth/refresh", headers=CSRF).status_code == 401
    with app.app_context():
        event = db.session.query(AuditLog).filter_by(action="auth.refresh_token_reuse").one()
        assert old not in (event.summary or "")
