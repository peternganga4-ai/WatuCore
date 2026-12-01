"""A department manager only sees leave and performance data for their own department."""

from datetime import date

from app.extensions import db
from app.models import Department, Employee, LeaveRequest, LeaveType, PerformanceReview, ReviewCycle
from tests.helpers import add_user, bearer, tenant, token_for


def _seed_two_departments():
    """Manager in Department A; a target employee in Department B with leave and a review."""
    org = tenant()
    dept_a = Department(organisation_id=org.id, name="Department A")
    dept_b = Department(organisation_id=org.id, name="Department B")
    db.session.add_all([dept_a, dept_b])
    db.session.flush()
    manager = Employee(organisation_id=org.id, department_id=dept_a.id, employee_number="M-001",
                       first_name="Department", last_name="Manager", email="manager@example.test")
    target = Employee(organisation_id=org.id, department_id=dept_b.id, employee_number="T-001",
                      first_name="Other", last_name="Department", email="target@example.test")
    db.session.add_all([manager, target])
    db.session.flush()
    manager_user = add_user(org, "dept-manager@example.test", "dept_manager", manager)
    leave_type = LeaveType(organisation_id=org.id, name="Annual")
    cycle = ReviewCycle(organisation_id=org.id, name="Q4 scope test",
                        starts_on=date(2026, 10, 1), ends_on=date(2026, 12, 31))
    create_cycle = ReviewCycle(organisation_id=org.id, name="Manual review test",
                               starts_on=date(2026, 1, 1), ends_on=date(2026, 3, 31))
    db.session.add_all([leave_type, cycle, create_cycle])
    db.session.flush()
    outside_leave = LeaveRequest(organisation_id=org.id, employee_id=target.id,
                                 leave_type_id=leave_type.id, start_date=date(2026, 11, 16),
                                 end_date=date(2026, 11, 16), days=1, status="Approved")
    inside_review = PerformanceReview(organisation_id=org.id, employee_id=manager.id,
                                      cycle_id=cycle.id, status="Pending")
    outside_review = PerformanceReview(organisation_id=org.id, employee_id=target.id,
                                       cycle_id=cycle.id, status="Pending")
    db.session.add_all([outside_leave, inside_review, outside_review])
    db.session.commit()
    return {"token": token_for(manager_user), "manager_id": manager.id, "target_id": target.id,
            "cycle_id": create_cycle.id, "outside_leave_id": outside_leave.id,
            "outside_review_id": outside_review.id}


def test_department_manager_leave_and_performance_data_stay_in_department(client):
    test_client, admin_access, _ = client
    with test_client.application.app_context():
        seed = _seed_two_departments()
    headers = bearer(seed["token"])

    def get(path):
        return test_client.get(path, headers=headers)

    leave_list = get("/api/v1/leave-requests?scope=all")
    assert leave_list.status_code == 200
    assert all(row["employeeRef"] != seed["target_id"] for row in leave_list.json["items"])
    assert get(f"/api/v1/leave-requests/{seed['outside_leave_id']}").status_code == 403
    calendar = get("/api/v1/leave/calendar")
    assert calendar.status_code == 200
    assert all(row["employeeId"] != "T-001" for row in calendar.json)
    leave_report = get("/api/v1/reports/leave")
    assert leave_report.status_code == 200
    assert all(row["employeeId"] != "T-001" for row in leave_report.json["rows"])
    assert get(f"/api/v1/performance/reviews/{seed['outside_review_id']}").status_code == 403

    reviews = get("/api/v1/performance/reviews")
    assert reviews.status_code == 200
    assert all(row["employeeRef"] != seed["target_id"] for row in reviews.json)
    assert get("/api/v1/performance/trend").status_code == 200
    assert get("/api/v1/performance/competencies").status_code == 200

    created = test_client.post("/api/v1/performance/reviews", json={
        "employeeRef": seed["manager_id"],
        "cycleId": seed["cycle_id"],
        "score": 4,
        "competencies": {"Communication": 4},
    }, headers=bearer(admin_access))
    assert created.status_code == 201
    assert created.json["score"] == 4
