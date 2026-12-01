"""Applying for leave notifies exactly the people who may decide it, once each."""

from datetime import timedelta

from app.extensions import db
from app.models import Employee, Notification
from tests.helpers import bearer
from tests.leave_helpers import apply, leave_company, weekday
from tests.notify_helpers import inbox, recipients, set_in_app, uid, user_of

SECRET = "Chemotherapy appointment at the oncology clinic"


def _company_admin_a(app):
    return user_of(app, "admin-a@example.test").id  # the conftest tenant-A admin


def _apply(client, token, weeks=10, **extra):
    start = weekday(weeks)
    end = start + timedelta(days=1)
    body = {"type": "Annual", "start": start.isoformat(), "end": end.isoformat(), **extra}
    return client[0].post("/api/v1/leave-requests", headers=bearer(token), json=body)


def test_an_employees_request_reaches_their_department_manager_and_hr_only(app, client):
    tokens = leave_company(app)
    assert _apply(client, tokens["employee"]).status_code == 201
    expected = {uid(app, "dept_manager"), uid(app, "hr_manager"), uid(app, "company_admin"),
                _company_admin_a(app)}
    assert recipients(app, "leave") == expected  # not the Finance manager, not the requester


def test_each_approver_gets_exactly_one_notification(app, client):
    tokens = leave_company(app)
    _apply(client, tokens["employee"])
    for role in ("dept_manager", "hr_manager", "company_admin"):
        [note] = inbox(app, uid(app, role))
        assert note.title == "Leave request awaiting your decision" and note.link == "/app/leave"


def test_a_managers_own_request_never_asks_them_to_approve_it(app, client):
    tokens = leave_company(app)
    assert _apply(client, tokens["dept_manager"]).status_code == 201
    assert uid(app, "dept_manager") not in recipients(app, "leave")
    assert uid(app, "hr_manager") in recipients(app, "leave")


def test_a_line_manager_in_another_department_is_told_about_direct_reports(app, client):
    tokens = leave_company(app)
    with app.app_context():
        db.session.get(Employee, tokens["employee_emp"]).manager_id = tokens["other_manager_emp"]
        db.session.commit()
    _apply(client, tokens["employee"])
    assert uid(app, "other_manager") in recipients(app, "leave")


def test_hr_filing_on_behalf_of_someone_is_not_notified_of_their_own_action(app, client):
    tokens = leave_company(app)
    filed = _apply(client, tokens["hr_manager"], employeeRef=tokens["employee_emp"])
    assert filed.status_code == 201
    assert uid(app, "hr_manager") not in recipients(app, "leave")
    assert uid(app, "dept_manager") in recipients(app, "leave")


def test_the_reason_never_appears_in_a_notification(app, client):
    tokens = leave_company(app)
    _apply(client, tokens["employee"], reason=SECRET, handover=SECRET)
    with app.app_context():
        texts = [f"{n.title} {n.body}" for n in db.session.query(Notification)]
    assert texts and not any("Chemotherapy" in text or "oncology" in text for text in texts)
    assert all("Annual leave" in text and weekday(10).isoformat() in text for text in texts)


def test_an_approver_who_switched_leave_off_is_skipped(app, client):
    tokens = leave_company(app)
    set_in_app(app, uid(app, "hr_manager"), leave=False)
    _apply(client, tokens["employee"])
    assert uid(app, "hr_manager") not in recipients(app, "leave")
    assert uid(app, "dept_manager") in recipients(app, "leave")


def test_a_rejected_application_notifies_nobody(app, client):
    tokens = leave_company(app)
    too_long = apply(client[0], tokens["employee"], weekday(10), weekday(10) + timedelta(days=40))
    assert too_long.status_code == 422 and recipients(app) == set()
