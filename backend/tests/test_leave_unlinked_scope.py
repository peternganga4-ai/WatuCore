"""A department manager with no employee record or no department must not see the leave
of employees who simply have no manager or no department (NULL ids never match)."""

from datetime import date

from app.extensions import db
from app.models import Department, LeaveRequest, LeaveType
from tests.helpers import add_employee, add_user, bearer, tenant, token_for


def _seed():
    org = tenant()
    dept = Department(organisation_id=org.id, name="Ops")
    leave_type = LeaveType(organisation_id=org.id, name="Sick")
    db.session.add_all([dept, leave_type])
    db.session.flush()
    loose = add_employee(org, "LOOSE-1")  # no department and no manager
    manager_emp = add_employee(org, "MGR-1", department_id=dept.id)
    member = add_employee(org, "OPS-1", department_id=dept.id, manager_id=manager_emp.id)
    requests = {}
    for key, emp in (("loose", loose), ("member", member)):
        requests[key] = LeaveRequest(organisation_id=org.id, employee_id=emp.id,
                                     leave_type_id=leave_type.id, start_date=date(2026, 12, 7),
                                     end_date=date(2026, 12, 8), days=2, reason="Private reason")
    db.session.add_all(requests.values())
    users = {"unlinked": add_user(org, "unlinked@example.test", "dept_manager"),
             "nodept": add_user(org, "nodept@example.test", "dept_manager", add_employee(org, "MGR-0")),
             "manager": add_user(org, "manager@example.test", "dept_manager", manager_emp)}
    db.session.commit()
    return {k: r.id for k, r in requests.items()}, {k: token_for(u) for k, u in users.items()}


def test_managers_without_link_or_department_cannot_see_unmanaged_leave(client):
    c, _, _ = client
    with c.application.app_context():
        ids, tok = _seed()
    for who in ("unlinked", "nodept"):
        h = bearer(tok[who])
        assert c.get(f"/api/v1/leave-requests/{ids['loose']}", headers=h).status_code == 403
        pending = c.get("/api/v1/leave-requests/pending", headers=h)
        assert pending.status_code == 200 and pending.json == []


def test_department_manager_keeps_team_leave_access(client):
    c, _, _ = client
    with c.application.app_context():
        ids, tok = _seed()
    h = bearer(tok["manager"])
    assert c.get(f"/api/v1/leave-requests/{ids['member']}", headers=h).status_code == 200
    assert c.get(f"/api/v1/leave-requests/{ids['loose']}", headers=h).status_code == 403
    pending = c.get("/api/v1/leave-requests/pending", headers=h).json
    assert [r["id"] for r in pending] == [ids["member"]]
