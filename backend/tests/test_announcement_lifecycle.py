"""Draft -> publish (notify once) -> expired, with edits that never re-notify."""

from datetime import date, timedelta

from app.extensions import db
from app.models import Announcement
from tests.announce_helpers import department_id, patch, post, publish, stored, titles
from tests.leave_helpers import leave_company
from tests.notify_helpers import recipients, uid


def _draft(app, client, tokens, **fields):
    created = post(client, tokens["hr_manager"], title="Draft notice", publish=False, **fields)
    assert created.status_code == 201 and created.get_json()["status"] == "Draft"
    return created.get_json()["id"]


def test_drafts_notify_nobody_and_only_managers_see_them(app, client):
    tokens = leave_company(app)
    _draft(app, client, tokens)
    assert recipients(app, "announcement") == set()
    assert "Draft notice" in titles(client, tokens["hr_manager"])
    for role in ("employee", "dept_manager", "other_manager"):
        assert "Draft notice" not in titles(client, tokens[role]), role


def test_publishing_notifies_the_audience_once_without_the_author(app, client):
    tokens = leave_company(app)
    draft = _draft(app, client, tokens, audience="department", audienceRef=department_id(app))
    published = publish(client, tokens["hr_manager"], draft)
    assert published.status_code == 200 and published.get_json()["status"] == "Published"
    assert recipients(app, "announcement") == {uid(app, "employee"), uid(app, "dept_manager")}
    assert publish(client, tokens["hr_manager"], draft).status_code == 409  # never twice
    assert patch(client, tokens["hr_manager"], draft, body="Corrected text").status_code == 200
    with app.app_context():
        from app.models import Notification
        assert db.session.query(Notification).filter_by(kind="announcement").count() == 2
    assert "Draft notice" in titles(client, tokens["employee"])


def test_editing_content_and_audience_is_validated_and_silent(app, client):
    tokens = leave_company(app)
    draft = _draft(app, client, tokens)
    renamed = patch(client, tokens["hr_manager"], draft, title="Renamed")
    assert renamed.get_json()["title"] == "Renamed"
    bad = patch(client, tokens["hr_manager"], draft, audience="employee", audienceRef="999999")
    assert bad.status_code == 422 and stored(app, draft).audience == "all"
    good = patch(client, tokens["hr_manager"], draft, audience="role", audienceRef="dept_manager")
    assert good.get_json()["audienceRef"] == "dept_manager" and recipients(app) == set()
    yesterday = (date.today() - timedelta(days=1)).isoformat()
    assert patch(client, tokens["hr_manager"], draft, expiresOn=yesterday).status_code == 422


def test_an_expired_draft_cannot_be_published_or_notify(app, client):
    tokens = leave_company(app)
    draft = _draft(app, client, tokens)
    with app.app_context():
        db.session.get(Announcement, draft).expires_on = date.today() - timedelta(days=1)
        db.session.commit()
    assert publish(client, tokens["hr_manager"], draft).status_code == 422
    assert recipients(app) == set() and not stored(app, draft).is_published


def test_expired_announcements_are_hidden_and_labelled(app, client):
    tokens = leave_company(app)
    live = post(client, tokens["hr_manager"], title="Soon gone").get_json()["id"]
    with app.app_context():
        db.session.get(Announcement, live).expires_on = date.today() - timedelta(days=1)
        db.session.commit()
    assert "Soon gone" not in titles(client, tokens["employee"])
    assert stored(app, live).status() == "Expired"


def test_deleting_removes_it_for_everyone(app, client):
    tokens = leave_company(app)
    live = post(client, tokens["hr_manager"], title="Short lived").get_json()["id"]
    from tests.helpers import bearer
    gone = client[0].delete(f"/api/v1/announcements/{live}", headers=bearer(tokens["hr_manager"]))
    assert gone.status_code == 200 and stored(app, live) is None
    assert "Short lived" not in titles(client, tokens["employee"])
    with app.app_context():
        from app.models import AuditLog
        assert db.session.query(AuditLog).filter_by(action="announcement.deleted").count() == 1
