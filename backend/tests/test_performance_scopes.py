"""Performance data follows employee (self), department manager and admin scopes."""

from datetime import date

from app.extensions import db
from app.models import Department, Employee, Goal, PerformanceReview, ReviewCycle
from tests.helpers import add_user, bearer, tenant, token_for


def _seed_performance_scope():
    org = tenant()
    own_dept = Department(organisation_id=org.id, name="Own Department")
    other_dept = Department(organisation_id=org.id, name="Other Department")
    db.session.add_all([own_dept, other_dept])
    db.session.flush()
    employee = Employee(organisation_id=org.id, department_id=own_dept.id,
                        employee_number="PERF-001", first_name="Own", last_name="Employee",
                        email="perf-employee@example.test")
    colleague = Employee(organisation_id=org.id, department_id=other_dept.id,
                         employee_number="PERF-002", first_name="Other", last_name="Employee",
                         email="perf-other@example.test")
    manager = Employee(organisation_id=org.id, department_id=own_dept.id,
                       employee_number="PERF-MGR", first_name="Team", last_name="Manager",
                       email="perf-manager@example.test")
    db.session.add_all([employee, colleague, manager])
    db.session.flush()
    employee_user = add_user(org, "perf-user@example.test", "employee", employee)
    manager_user = add_user(org, "perf-manager-user@example.test", "dept_manager", manager)
    cycle = ReviewCycle(organisation_id=org.id, name="Performance scope test",
                        starts_on=date(2026, 1, 1), ends_on=date(2026, 12, 31))
    db.session.add(cycle)
    db.session.flush()
    db.session.add_all([
        PerformanceReview(organisation_id=org.id, cycle_id=cycle.id, employee_id=employee.id,
                          reviewer_id=manager.id, score=4.5, status="Reviewed",
                          feedback="Strong work"),
        PerformanceReview(organisation_id=org.id, cycle_id=cycle.id, employee_id=colleague.id,
                          score=2.0, status="Reviewed", feedback="Other team's review"),
        Goal(organisation_id=org.id, employee_id=employee.id, title="Own goal"),
        Goal(organisation_id=org.id, employee_id=colleague.id, title="Other goal"),
    ])
    db.session.commit()
    return token_for(employee_user), token_for(manager_user)


def test_performance_endpoints_follow_employee_manager_and_admin_scopes(client):
    test_client, admin_access, _ = client
    with test_client.application.app_context():
        employee_token, manager_token = _seed_performance_scope()

    def get(path, token):
        return test_client.get(path, headers=bearer(token))

    own_data = get("/api/v1/performance/me", employee_token)
    assert own_data.status_code == 200
    assert [row["employeeId"] for row in own_data.json["reviews"]] == ["PERF-001"]
    assert [row["title"] for row in own_data.json["goals"]] == ["Own goal"]
    assert own_data.json["history"] == [{"label": "Performance scope test", "value": 4.5}]
    assert own_data.json["feedback"][0]["feedback"] == "Strong work"
    assert get("/api/v1/performance/trend", employee_token).status_code == 403
    assert get("/api/v1/performance/departments", employee_token).status_code == 403

    # The manager's aggregates cover only their own department.
    manager_trend = get("/api/v1/performance/trend", manager_token)
    manager_departments = get("/api/v1/performance/departments", manager_token)
    assert manager_trend.status_code == manager_departments.status_code == 200
    assert manager_trend.json == [{"label": "Performance scope test", "value": 4.5}]
    assert [row["label"] for row in manager_departments.json] == ["Own Department"]
    manager_self = get("/api/v1/performance/me", manager_token)
    assert manager_self.status_code == 200
    assert manager_self.json["goals"] == []

    assert get("/api/v1/performance/trend", admin_access).status_code == 200
    admin_departments = get("/api/v1/performance/departments", admin_access)
    assert admin_departments.status_code == 200
    labels = {row["label"] for row in admin_departments.json}
    assert labels == {"Own Department", "Other Department"}
