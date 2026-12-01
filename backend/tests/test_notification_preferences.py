"""In-app preferences decide delivery; defaults deliver; security is never silenced."""

from app.extensions import db
from app.services.notification_service import notify
from tests.leave_helpers import leave_company
from tests.notify_helpers import inbox, set_in_app, uid


def _send(app, user_id, kind):
    with app.app_context():
        from app.models import User
        user = db.session.get(User, user_id)
        created = notify(user.id, user.organisation_id, "Title", "Body", kind=kind)
        db.session.commit()
        return created is not None


def test_users_without_preferences_receive_every_category(app, client):
    leave_company(app)
    employee = uid(app, "employee")
    for kind in ("leave", "payroll", "performance", "announcement", "info"):
        assert _send(app, employee, kind)
    assert len(inbox(app, employee)) == 5


def test_a_disabled_category_is_skipped_and_others_still_arrive(app, client):
    leave_company(app)
    employee = uid(app, "employee")
    set_in_app(app, employee, leave=False)
    assert not _send(app, employee, "leave")
    assert not _send(app, employee, "approval")  # approvals belong to the leave category
    assert _send(app, employee, "payroll")
    assert [n.kind for n in inbox(app, employee)] == ["payroll"]


def test_turning_in_app_off_silences_everything_except_security(app, client):
    leave_company(app)
    employee = uid(app, "employee")
    set_in_app(app, employee, enabled=False)
    assert not _send(app, employee, "announcement")
    assert _send(app, employee, "security")
    assert [n.kind for n in inbox(app, employee)] == ["security"]


def test_security_notifications_ignore_category_switches(app, client):
    leave_company(app)
    employee = uid(app, "employee")
    set_in_app(app, employee, system=False, leave=False)
    assert _send(app, employee, "security")
    assert not _send(app, employee, "info")  # ordinary system notices respect the switch


def test_one_users_preferences_never_affect_another(app, client):
    leave_company(app)
    set_in_app(app, uid(app, "employee"), leave=False)
    assert _send(app, uid(app, "hr_manager"), "leave")


def test_preferences_saved_through_the_api_are_enforced(app, client):
    from tests.helpers import bearer

    tokens = leave_company(app)
    saved = client[0].patch("/api/v1/notifications/preferences", headers=bearer(tokens["employee"]),
                            json={"channels": {"inApp": {"payroll": False}}})
    assert saved.status_code == 200 and saved.get_json()["inApp"]["payroll"] is False
    assert not _send(app, uid(app, "employee"), "payroll")
    assert _send(app, uid(app, "employee"), "leave")
