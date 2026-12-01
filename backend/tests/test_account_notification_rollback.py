"""Account and deactivation notifications share the business transaction."""

import pytest

from app.extensions import db
from app.models import Employee, Notification
from app.services.admin_service import user_changes
from app.services.employee_service import deactivation
from tests.account_notify_helpers import people
from tests.helpers import bearer


def _boom(*args, **kwargs):
    raise RuntimeError("simulated failure after the notification was queued")


def _count(app):
    with app.app_context():
        return db.session.query(Notification).count()


def test_a_failed_password_reset_leaves_no_notification(app, client, monkeypatch):
    ids = people(app)
    monkeypatch.setattr(user_changes, "audit", _boom)
    with pytest.raises(RuntimeError):
        client[0].post(f"/api/v1/admin/users/{ids['linked']}/reset-password",
                       headers=bearer(client[1]), json={"password": "Reset#Pass2026x"})
    assert _count(app) == 0


def test_a_failed_role_change_leaves_no_notification(app, client, monkeypatch):
    ids = people(app)
    monkeypatch.setattr(user_changes, "audit", _boom)
    with pytest.raises(RuntimeError):
        client[0].patch(f"/api/v1/admin/users/{ids['linked']}", headers=bearer(client[1]),
                        json={"role": "payroll_officer"})
    assert _count(app) == 0


def test_a_failed_deactivation_leaves_no_notification(app, client, monkeypatch):
    ids = people(app)
    monkeypatch.setattr(deactivation, "audit", _boom)
    with pytest.raises(RuntimeError):
        client[0].post("/api/v1/employees/ACC-1/deactivate", headers=bearer(client[1]), json={})
    assert _count(app) == 0
    with app.app_context():
        assert db.session.get(Employee, ids["linked_emp"]).is_active
