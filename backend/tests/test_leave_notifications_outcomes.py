"""Decisions and cancellations notify the right side of the request, without private details."""

from app.extensions import db
from app.models import Notification
from tests.helpers import bearer
from tests.leave_helpers import apply, leave_company, weekday
from tests.notify_helpers import inbox, recipients, tenant_b_login, uid


def _pending(app, client, tokens, weeks=10):
    response = apply(client[0], tokens["employee"], weekday(weeks), weekday(weeks))
    assert response.status_code == 201
    with app.app_context():  # start each scenario with an empty inbox
        db.session.query(Notification).delete()
        db.session.commit()
    return response.get_json()["id"]


def _decide(client, token, request_id, decision, comment=None):
    return client[0].patch(f"/api/v1/leave-requests/{request_id}", headers=bearer(token),
                           json={"decision": decision, "comment": comment})


def _cancel(client, token, request_id):
    return client[0].delete(f"/api/v1/leave-requests/{request_id}", headers=bearer(token))


def test_approval_tells_the_employee_the_outcome_and_dates(app, client):
    tokens = leave_company(app)
    request_id = _pending(app, client, tokens)
    assert _decide(client, tokens["dept_manager"], request_id, "Approved").status_code == 200
    [note] = inbox(app, uid(app, "employee"))
    assert note.title == "Leave request approved" and weekday(10).isoformat() in note.body
    assert recipients(app) == {uid(app, "employee")}


def test_rejection_tells_the_employee_without_copying_the_comment(app, client):
    tokens = leave_company(app)
    request_id = _pending(app, client, tokens)
    _decide(client, tokens["hr_manager"], request_id, "Rejected",
            comment="Medical note: diagnosis X")
    [note] = inbox(app, uid(app, "employee"))
    assert note.title == "Leave request rejected" and "diagnosis" not in note.body


def test_an_unauthorised_decision_notifies_nobody(app, client):
    tokens = leave_company(app)
    request_id = _pending(app, client, tokens)
    assert _decide(client, tokens["other_manager"], request_id, "Approved").status_code == 403
    assert recipients(app) == set()


def test_requester_cancelling_pending_leave_tells_the_approvers(app, client):
    tokens = leave_company(app)
    request_id = _pending(app, client, tokens)
    assert _cancel(client, tokens["employee"], request_id).status_code == 200
    got = recipients(app, "leave")
    assert {uid(app, "dept_manager"), uid(app, "hr_manager")} <= got
    assert uid(app, "employee") not in got and uid(app, "other_manager") not in got
    assert inbox(app, uid(app, "hr_manager"))[0].title == "Leave request cancelled"


def test_approver_cancelling_approved_leave_tells_only_the_employee(app, client):
    tokens = leave_company(app)
    request_id = _pending(app, client, tokens)
    _decide(client, tokens["dept_manager"], request_id, "Approved")
    with app.app_context():
        db.session.query(Notification).delete()
        db.session.commit()
    assert _cancel(client, tokens["hr_manager"], request_id).status_code == 200
    [note] = inbox(app, uid(app, "employee"))
    assert note.title == "Your leave was cancelled" and recipients(app) == {uid(app, "employee")}


def test_refused_cancellations_notify_nobody(app, client):
    tokens = leave_company(app)
    request_id = _pending(app, client, tokens)
    assert _cancel(client, tokens["other_manager"], request_id).status_code == 403
    assert recipients(app) == set()


def test_leave_notifications_never_reach_another_tenant(app, client):
    tokens = leave_company(app)
    tenant_b_hr, _ = tenant_b_login(app)
    request_id = apply(client[0], tokens["employee"], weekday(10), weekday(10)).get_json()["id"]
    _decide(client, tokens["hr_manager"], request_id, "Approved")
    assert tenant_b_hr not in recipients(app)
