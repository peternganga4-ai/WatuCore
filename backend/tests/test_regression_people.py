"""Regression tests for crashes in leave approval, announcements and departments.

Each test drives the real endpoint, which raised AttributeError (HTTP 500)
before it was fixed, and checks the observable result rather than only
the status code.
"""

from datetime import date

from app.extensions import db
from app.models import (Announcement, AuditLog, Department, Employee, LeaveBalance,
                        LeaveRequest, LeaveType)
from tests.helpers import add_user, bearer, tenant, token_for


def _employee(org, number, **extra):
    return Employee(organisation_id=org.id, employee_number=number, first_name="Emp",
                    last_name=number, email=f"{number.lower()}@example.test", **extra)


def test_manager_can_approve_leave_and_audit_names_the_approver(client):
    test_client, _admin_access, _ = client
    with test_client.application.app_context():
        org = tenant()
        manager = _employee(org, "M-001")
        db.session.add(manager)
        db.session.flush()
        requester = _employee(org, "E-001", manager_id=manager.id)
        annual = LeaveType(organisation_id=org.id, name="Annual")
        db.session.add_all([requester, annual])
        db.session.flush()
        db.session.add(LeaveBalance(organisation_id=org.id, employee_id=requester.id,
                                    leave_type_id=annual.id, leave_year=2026,
                                    entitled_days=21, pending_days=2))
        request = LeaveRequest(organisation_id=org.id, employee_id=requester.id,
                               leave_type_id=annual.id, start_date=date(2026, 12, 7),
                               end_date=date(2026, 12, 8), days=2)
        approver = add_user(org, "mgr@example.test", "dept_manager", employee=manager)
        db.session.add(request)
        db.session.commit()
        request_id, access = request.id, token_for(approver)

    response = test_client.patch(f"/api/v1/leave-requests/{request_id}",
                                 json={"decision": "Approved"}, headers=bearer(access))
    assert response.status_code == 200
    with test_client.application.app_context():
        assert db.session.get(LeaveRequest, request_id).status == "Approved"
        balance = db.session.query(LeaveBalance).one()
        assert (float(balance.taken_days), float(balance.pending_days)) == (2.0, 0.0)
        entry = db.session.query(AuditLog).filter_by(action="leave.approved").one()
        assert entry.summary.endswith("by mgr")


def test_admin_can_publish_announcement_with_author_name(client):
    test_client, access, _ = client
    response = test_client.post("/api/v1/announcements", headers=bearer(access),
                                json={"title": "Office closed", "body": "Closed on Friday."})
    assert response.status_code in (200, 201)
    with test_client.application.app_context():
        assert db.session.query(Announcement).one().author_name == "Admin A"


def test_department_list_shows_the_head_employees_full_name(client):
    test_client, access, _ = client
    with test_client.application.app_context():
        org = tenant()
        head = _employee(org, "H-001")
        db.session.add(head)
        db.session.flush()
        db.session.add(Department(organisation_id=org.id, name="Finance",
                                  head_employee_id=head.id))
        db.session.commit()

    response = test_client.get("/api/v1/departments", headers=bearer(access))
    assert response.status_code == 200
    rows = response.get_json()
    rows = rows.get("items", rows) if isinstance(rows, dict) else rows
    assert [row["head"] for row in rows if row["name"] == "Finance"] == ["Emp H-001"]
