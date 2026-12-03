"""The approver column names whoever decided a request; only undecided requests are
"Pending assignment"."""

from tests.leave_helpers import apply, decide, leave_company, weekday


def _approver(client, token, request_id):
    return client.get(f"/api/v1/leave-requests/{request_id}",
                      headers={"Authorization": f"Bearer {token}"}).get_json()["approver"]


def test_rejected_request_names_the_decider_not_pending_assignment(app, client):
    c, _, _ = client
    tokens = leave_company(app)
    made = apply(c, tokens["employee"], weekday(3), weekday(3)).get_json()
    assert _approver(c, tokens["employee"], made["id"]) == "Pending assignment"
    assert decide(c, tokens["hr_manager"], made["id"], "Rejected").status_code == 200
    assert _approver(c, tokens["employee"], made["id"]) == "Emp HR-MANAGER"


def test_approved_request_still_names_the_approving_employee(app, client):
    c, _, _ = client
    tokens = leave_company(app)
    made = apply(c, tokens["employee"], weekday(4), weekday(4)).get_json()
    assert decide(c, tokens["dept_manager"], made["id"]).status_code == 200
    assert _approver(c, tokens["employee"], made["id"]) == "Emp DEPT-MANAGER"


def test_cancelled_request_is_not_shown_as_awaiting_assignment(app, client):
    c, _, _ = client
    tokens = leave_company(app)
    made = apply(c, tokens["employee"], weekday(5), weekday(5)).get_json()
    cancel = c.delete(f"/api/v1/leave-requests/{made['id']}",
                      headers={"Authorization": f"Bearer {tokens['employee']}"})
    assert cancel.status_code == 200
    assert _approver(c, tokens["employee"], made["id"]) == "—"
