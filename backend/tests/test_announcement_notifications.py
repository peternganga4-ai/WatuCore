"""Publishing notifies exactly the audience, once each, never the author or drafts."""

from app.extensions import db
from app.models import Department, User
from app.services.notification_service import create_announcement, principal_for
from tests.helpers import bearer
from tests.leave_helpers import leave_company
from tests.notify_helpers import recipients, uid


def _publish(client, token, **payload):
    body = {"title": "Notice", "body": "Please read.", **payload}
    response = client[0].post("/api/v1/announcements", headers=bearer(token), json=body)
    assert response.status_code == 201, response.get_json()
    return response


def _ops(app):
    with app.app_context():
        return str(db.session.query(Department).filter_by(name="Ops").one().id)


def test_department_announcements_notify_only_that_department(app, client):
    tokens = leave_company(app)
    _publish(client, tokens["hr_manager"], audience="department", audienceRef=_ops(app))
    assert recipients(app, "announcement") == {uid(app, "employee"), uid(app, "dept_manager")}


def test_role_announcements_notify_only_that_role(app, client):
    tokens = leave_company(app)
    _publish(client, tokens["hr_manager"], audience="role", audienceRef="dept_manager")
    assert recipients(app, "announcement") == {uid(app, "dept_manager"), uid(app, "other_manager")}


def test_employee_announcements_notify_only_that_employee(app, client):
    tokens = leave_company(app)
    _publish(client, tokens["hr_manager"], audience="employee",
             audienceRef=str(tokens["employee_emp"]))
    assert recipients(app, "announcement") == {uid(app, "employee")}


def test_a_target_without_a_reference_is_refused_and_notifies_nobody(app, client):
    tokens = leave_company(app)
    body = {"title": "Notice", "body": "Please read.", "audience": "department"}
    response = client[0].post("/api/v1/announcements", headers=bearer(tokens["hr_manager"]),
                              json=body)
    assert response.status_code == 422 and recipients(app, "announcement") == set()


def test_everyone_announcements_skip_the_author_and_other_tenants(app, client):
    tokens = leave_company(app)
    _publish(client, tokens["hr_manager"])
    with app.app_context():
        tenant_a = {u.id for u in db.session.query(User).filter(User.organisation_id.isnot(None))
                    if u.organisation.slug == "tenant-a"}
    assert recipients(app, "announcement") == tenant_a - {uid(app, "hr_manager")}


def test_unpublished_announcements_notify_nobody(app, client):
    leave_company(app)
    with app.app_context():
        author = db.session.get(User, uid(app, "hr_manager"))
        create_announcement(principal_for(author),
                            {"title": "Draft", "body": "Later", "is_published": False})
    assert recipients(app, "announcement") == set()
