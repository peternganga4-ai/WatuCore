"""Inbox integrity: own items only, read_at recorded, dismiss deletes, exact unread count."""

from app.extensions import db
from app.models import Notification, User
from app.services.notification_service import notify
from tests.helpers import bearer
from tests.leave_helpers import leave_company
from tests.notify_helpers import inbox, tenant_b_login, uid

API = "/api/v1/notifications"


def _seed(app, user_id, count=1):
    with app.app_context():
        user = db.session.get(User, user_id)
        rows = [notify(user.id, user.organisation_id, f"N{i}", "Body", kind="info")
                for i in range(count)]
        db.session.commit()
        return [row.id for row in rows]


def test_marking_one_read_sets_read_at(app, client):
    tokens = leave_company(app)
    [nid] = _seed(app, uid(app, "employee"))
    response = client[0].patch(f"{API}/{nid}", headers=bearer(tokens["employee"]),
                               json={"read": True})
    assert response.status_code == 200 and response.get_json()["read"] is True
    [row] = inbox(app, uid(app, "employee"))
    assert row.is_read and row.read_at is not None


def test_read_all_sets_read_at_and_leaves_other_users_alone(app, client):
    tokens = leave_company(app)
    _seed(app, uid(app, "employee"), 3)
    [other] = _seed(app, uid(app, "hr_manager"))
    marked = client[0].post(f"{API}/read-all", headers=bearer(tokens["employee"])).get_json()
    assert marked["count"] == 3
    assert all(n.is_read and n.read_at for n in inbox(app, uid(app, "employee")))
    assert not inbox(app, uid(app, "hr_manager"))[0].is_read and other


def test_nobody_can_read_or_dismiss_someone_elses_notification(app, client):
    tokens = leave_company(app)
    [nid] = _seed(app, uid(app, "hr_manager"))
    assert client[0].patch(f"{API}/{nid}", headers=bearer(tokens["employee"])).status_code == 404
    assert client[0].delete(f"{API}/{nid}", headers=bearer(tokens["employee"])).status_code == 404
    [row] = inbox(app, uid(app, "hr_manager"))
    assert not row.is_read and row.read_at is None


def test_other_tenants_cannot_see_or_touch_notifications(app, client):
    tokens = leave_company(app)
    [nid] = _seed(app, uid(app, "employee"))
    _, token_b = tenant_b_login(app)
    assert client[0].get(API, headers=bearer(token_b)).get_json() == {"items": [], "unread": 0}
    assert client[0].patch(f"{API}/{nid}", headers=bearer(token_b)).status_code == 404
    assert client[0].delete(f"{API}/{nid}", headers=bearer(token_b)).status_code == 404
    assert client[0].get(API, headers=bearer(tokens["employee"])).get_json()["unread"] == 1


def test_dismiss_deletes_the_row_even_when_unread(app, client):
    tokens = leave_company(app)
    keep, drop = _seed(app, uid(app, "employee"), 2)
    response = client[0].delete(f"{API}/{drop}", headers=bearer(tokens["employee"]))
    assert response.status_code == 200 and response.get_json() == {"id": drop, "dismissed": True}
    with app.app_context():
        assert db.session.get(Notification, drop) is None
    assert [n.id for n in inbox(app, uid(app, "employee"))] == [keep]


def test_unread_count_is_exact_beyond_the_list_limit(app, client):
    tokens = leave_company(app)
    _seed(app, uid(app, "employee"), 60)
    body = client[0].get(API, headers=bearer(tokens["employee"])).get_json()
    assert len(body["items"]) == 50 and body["unread"] == 60
    first = body["items"][0]["id"]
    client[0].patch(f"{API}/{first}", headers=bearer(tokens["employee"]))
    limited = client[0].get(f"{API}?limit=5", headers=bearer(tokens["employee"])).get_json()
    assert len(limited["items"]) == 5 and limited["unread"] == 59


def test_clear_removes_only_the_callers_read_items(app, client):
    tokens = leave_company(app)
    read_id, unread_id = _seed(app, uid(app, "employee"), 2)
    _seed(app, uid(app, "hr_manager"))
    client[0].patch(f"{API}/{read_id}", headers=bearer(tokens["employee"]))
    cleared = client[0].post(f"{API}/clear", headers=bearer(tokens["employee"])).get_json()
    assert cleared["count"] == 1
    assert [n.id for n in inbox(app, uid(app, "employee"))] == [unread_id]
    assert len(inbox(app, uid(app, "hr_manager"))) == 1
