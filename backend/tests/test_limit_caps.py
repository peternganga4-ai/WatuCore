"""List limits have sane defaults, a hard maximum and consistent errors."""

import pytest

from app.extensions import db
from app.models import Announcement, Notification, User
from tests.helpers import bearer, tenant


def _admin(app):
    with app.app_context():
        return db.session.query(User).filter_by(email="admin-a@example.test").one()


def _seed_notifications(app, count):
    admin = _admin(app)
    with app.app_context():
        db.session.add_all([
            Notification(organisation_id=admin.organisation_id, user_id=admin.id,
                         title=f"N{i}", body="b", kind="info")
            for i in range(count)])
        db.session.commit()


def _get(client, path):
    return client[0].get(path, headers=bearer(client[1]))


def test_notification_limit_defaults_caps_and_counts(app, client):
    _seed_notifications(app, 120)
    assert len(_get(client, "/api/v1/notifications").get_json()["items"]) == 50
    capped = _get(client, "/api/v1/notifications?limit=1000000").get_json()
    assert len(capped["items"]) == 100 and capped["unread"] == 120
    assert len(_get(client, "/api/v1/notifications?limit=3").get_json()["items"]) == 3


@pytest.mark.parametrize("value", ["0", "-5", "abc", "2.5"])
def test_invalid_limits_are_422(app, client, value):
    assert _get(client, f"/api/v1/notifications?limit={value}").status_code == 422
    assert _get(client, f"/api/v1/announcements?limit={value}").status_code == 422


def test_announcement_limit_is_capped(app, client):
    with app.app_context():
        org = tenant()
        db.session.add_all([Announcement(organisation_id=org.id, title=f"A{i}", body="Body")
                            for i in range(120)])
        db.session.commit()
    assert len(_get(client, "/api/v1/announcements").get_json()) == 50
    assert len(_get(client, "/api/v1/announcements?limit=5000").get_json()) == 100


def test_page_size_rules_are_unchanged(app, client):
    assert _get(client, "/api/v1/employees?perPage=200").status_code == 200
    assert _get(client, "/api/v1/employees?perPage=201").status_code == 422
    assert _get(client, "/api/v1/employees?perPage=0").status_code == 422
