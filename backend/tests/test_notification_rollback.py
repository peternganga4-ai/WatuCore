"""Notifications share the business transaction: a failed action leaves none behind."""

import pytest

from app.extensions import db
from app.models import LeaveRequest, Notification, User
from app.services import leave_approval
from app.services.leave_service import applications
from app.services.notification_service import notify
from tests.helpers import bearer
from tests.leave_helpers import apply, leave_company, weekday
from tests.notify_helpers import uid


def _boom(*args, **kwargs):
    raise RuntimeError("simulated failure after the notifications were queued")


def _counts(app):
    with app.app_context():
        return db.session.query(Notification).count(), db.session.query(LeaveRequest).count()


def test_notify_itself_never_commits(app, client):
    leave_company(app)
    with app.app_context():
        user = db.session.get(User, uid(app, "employee"))
        notify(user.id, user.organisation_id, "Queued", "Body", kind="leave")
        db.session.rollback()
    assert _counts(app)[0] == 0


def test_a_failed_application_rolls_back_its_notifications(app, client, monkeypatch):
    tokens = leave_company(app)
    monkeypatch.setattr(applications, "audit", _boom)  # where apply_leave looks it up
    with pytest.raises(RuntimeError):
        apply(client[0], tokens["employee"], weekday(10), weekday(10))
    assert _counts(app) == (0, 0)


def test_a_failed_decision_rolls_back_the_outcome_notification(app, client, monkeypatch):
    tokens = leave_company(app)
    request_id = apply(client[0], tokens["employee"], weekday(10), weekday(10)).get_json()["id"]
    before = _counts(app)[0]
    monkeypatch.setattr(leave_approval, "audit", _boom)
    with pytest.raises(RuntimeError):
        client[0].patch(f"/api/v1/leave-requests/{request_id}",
                        headers=bearer(tokens["hr_manager"]), json={"decision": "Approved"})
    assert _counts(app)[0] == before
    with app.app_context():
        assert db.session.get(LeaveRequest, request_id).status == "Pending"
