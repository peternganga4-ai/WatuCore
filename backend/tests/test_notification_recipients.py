"""Recipient lookups stay inside one tenant, respect scope, and never duplicate."""

from app.extensions import db
from app.models import User
from app.services.notification_service import notify_managers, notify_users
from tests.helpers import tenant
from tests.leave_helpers import leave_company
from tests.notify_helpers import recipients, tenant_b_login, uid, user_of


def test_notify_managers_reaches_only_company_wide_leave_managers_in_the_tenant(app, client):
    leave_company(app)
    tenant_b_login(app, "hr_manager")
    with app.app_context():
        sent = notify_managers(tenant().id, "Waiting", "A request needs a decision.")
        db.session.commit()
    managers = {uid(app, "hr_manager"), uid(app, "company_admin"),
                user_of(app, "admin-a@example.test").id}
    assert recipients(app) == managers and sent == 3  # no department managers, no tenant B


def test_notify_managers_skips_the_excluded_actor(app, client):
    leave_company(app)
    with app.app_context():
        notify_managers(tenant().id, "Waiting", "Body", exclude_user_id=uid(app, "hr_manager"))
        db.session.commit()
    assert uid(app, "hr_manager") not in recipients(app)


def test_inactive_users_are_never_recipients(app, client):
    leave_company(app)
    with app.app_context():
        db.session.get(User, uid(app, "company_admin")).is_active = False
        notify_managers(tenant().id, "Waiting", "Body")
        db.session.commit()
    assert uid(app, "company_admin") not in recipients(app)


def test_a_user_listed_twice_is_notified_once(app, client):
    leave_company(app)
    with app.app_context():
        hr = db.session.get(User, uid(app, "hr_manager"))
        assert notify_users([hr, hr, hr], hr.organisation_id, "Once", "Body") == 1
        db.session.commit()
    from tests.notify_helpers import inbox
    assert len(inbox(app, uid(app, "hr_manager"))) == 1
