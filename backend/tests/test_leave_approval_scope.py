"""Company-wide leave approval for admins and HR; never one's own (HW-01)."""

import pytest

from app.extensions import db
from app.models import AuditLog
from tests.helpers import bearer
from tests.leave_helpers import apply, decide, leave_company, weekday


@pytest.mark.parametrize("approver", ["company_admin", "hr_manager"])
def test_admins_and_hr_approve_across_departments(app, client, approver):
    tokens = leave_company(app)
    request_id = apply(client[0], tokens["employee"], weekday(4), weekday(4)).get_json()["id"]
    response = decide(client[0], tokens[approver], request_id)
    assert response.status_code == 200 and response.get_json()["status"] == "Approved"
    with app.app_context():
        assert db.session.query(AuditLog).filter_by(action="leave.approved").count() == 1


@pytest.mark.parametrize("approver", ["company_admin", "hr_manager", "dept_manager"])
def test_nobody_approves_their_own_leave(app, client, approver):
    tokens = leave_company(app)
    request_id = apply(client[0], tokens[approver], weekday(5), weekday(5)).get_json()["id"]
    assert decide(client[0], tokens[approver], request_id).status_code == 403


def test_department_manager_scope_is_unchanged(app, client):
    tokens = leave_company(app)
    own_dept = apply(client[0], tokens["employee"], weekday(6), weekday(6)).get_json()["id"]
    other_dept = apply(client[0], tokens["hr_manager"], weekday(6), weekday(6)).get_json()["id"]
    assert decide(client[0], tokens["dept_manager"], own_dept).status_code == 200
    assert decide(client[0], tokens["dept_manager"], other_dept).status_code == 403


def test_employees_cannot_approve_or_reject(app, client):
    tokens = leave_company(app)
    request_id = apply(client[0], tokens["hr_manager"], weekday(7), weekday(7)).get_json()["id"]
    for verdict in ("Approved", "Rejected"):
        assert decide(client[0], tokens["employee"], request_id, verdict).status_code == 403


def test_pending_queue_lists_others_never_your_own(app, client):
    tokens = leave_company(app)
    mine = apply(client[0], tokens["hr_manager"], weekday(8), weekday(8)).get_json()["id"]
    theirs = apply(client[0], tokens["employee"], weekday(8), weekday(8)).get_json()["id"]
    queue = client[0].get("/api/v1/leave-requests/pending", headers=bearer(tokens["hr_manager"]))
    ids = {row["id"] for row in queue.get_json()}
    assert theirs in ids and mine not in ids
