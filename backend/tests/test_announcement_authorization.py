"""Only announcement managers of the same tenant can change announcements; rollback is clean."""

import pytest

from app.extensions import db
from app.models import Notification
from app.services.notification_service import announcement_lifecycle
from tests.announce_helpers import API, patch, post, publish, stored, titles
from tests.helpers import bearer
from tests.leave_helpers import leave_company
from tests.notify_helpers import tenant_b_login


def _draft(client, tokens):
    return post(client, tokens["hr_manager"], title="Internal", publish=False).get_json()["id"]


def test_staff_cannot_edit_publish_or_delete(app, client):
    tokens = leave_company(app)
    draft = _draft(client, tokens)
    for role in ("employee", "dept_manager"):
        token = tokens[role]
        assert patch(client, token, draft, title="Hijacked").status_code == 403, role
        assert publish(client, token, draft).status_code == 403, role
        assert client[0].delete(f"{API}/{draft}", headers=bearer(token)).status_code == 403, role
    assert stored(app, draft).title == "Internal" and not stored(app, draft).is_published


def test_another_tenants_manager_cannot_see_or_touch_it(app, client):
    tokens = leave_company(app)
    draft = _draft(client, tokens)
    _, token_b = tenant_b_login(app)
    assert "Internal" not in titles(client, token_b)
    assert patch(client, token_b, draft, title="Other tenant").status_code == 404
    assert publish(client, token_b, draft).status_code == 404
    assert client[0].delete(f"{API}/{draft}", headers=bearer(token_b)).status_code == 404
    assert stored(app, draft) is not None and stored(app, draft).title == "Internal"


def _boom(*args, **kwargs):
    raise RuntimeError("simulated failure after the notifications were queued")


def test_a_failed_publish_rolls_back_the_notifications(app, client, monkeypatch):
    tokens = leave_company(app)
    draft = _draft(client, tokens)
    monkeypatch.setattr(announcement_lifecycle, "audit", _boom)
    with pytest.raises(RuntimeError):
        publish(client, tokens["hr_manager"], draft)
    with app.app_context():
        assert db.session.query(Notification).count() == 0
    assert not stored(app, draft).is_published
