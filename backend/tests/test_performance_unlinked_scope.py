"""Logins without an employee record (or managers without a department) must not match
reviews whose reviewer or department is empty: NULL ids are not an identity."""

from datetime import date

from app.extensions import db
from app.models import Department, PerformanceReview, ReviewCycle
from tests.helpers import add_employee, add_user, bearer, tenant, token_for


def _seed():
    org = tenant()
    dept = Department(organisation_id=org.id, name="Engineering")
    db.session.add(dept)
    db.session.flush()
    top = add_employee(org, "TOP-1")  # no department, no manager: review has no reviewer
    reviewer = add_employee(org, "REV-1", department_id=dept.id)
    staff = add_employee(org, "STF-1", department_id=dept.id, manager_id=reviewer.id)
    cycle = ReviewCycle(organisation_id=org.id, name="FY26",
                        starts_on=date(2026, 1, 1), ends_on=date(2026, 12, 31))
    db.session.add(cycle)
    db.session.flush()
    unassigned = PerformanceReview(organisation_id=org.id, cycle_id=cycle.id, employee_id=top.id,
                                   status="Reviewed", score=4.0, feedback="Confidential")
    assigned = PerformanceReview(organisation_id=org.id, cycle_id=cycle.id, employee_id=staff.id,
                                 reviewer_id=reviewer.id, status="Pending")
    db.session.add_all([unassigned, assigned])
    users = {"unlinked": add_user(org, "unlinked@example.test", "employee"),
             "nodept": add_user(org, "nodept@example.test", "dept_manager", add_employee(org, "MGR-0")),
             "reviewer": add_user(org, "reviewer@example.test", "dept_manager", reviewer)}
    db.session.commit()
    return unassigned.id, assigned.id, {k: token_for(u) for k, u in users.items()}


def test_unlinked_login_cannot_read_list_or_score_unassigned_reviews(client):
    c, _, _ = client
    with c.application.app_context():
        unassigned, _, tok = _seed()
    h = bearer(tok["unlinked"])
    assert c.get(f"/api/v1/performance/reviews/{unassigned}", headers=h).status_code == 403
    for scope in ("all", "mine", "to-review"):
        listed = c.get(f"/api/v1/performance/reviews?scope={scope}", headers=h)
        assert listed.status_code == 200 and listed.json == []
    edit = c.patch(f"/api/v1/performance/reviews/{unassigned}", headers=h, json={"score": 0.5})
    assert edit.status_code == 403
    with c.application.app_context():
        assert float(db.session.get(PerformanceReview, unassigned).score) == 4.0


def test_manager_without_department_does_not_see_department_less_reviews(client):
    c, _, _ = client
    with c.application.app_context():
        unassigned, _, tok = _seed()
    h = bearer(tok["nodept"])
    assert c.get(f"/api/v1/performance/reviews/{unassigned}", headers=h).status_code == 403
    assert c.get("/api/v1/performance/reviews", headers=h).json == []
    assert c.get("/api/v1/performance/trend", headers=h).json == []
    assert c.get("/api/v1/performance/analytics", headers=h).json["total"] == 0


def test_assigned_reviewer_and_admin_keep_access(client):
    c, admin, _ = client
    with c.application.app_context():
        unassigned, assigned, tok = _seed()
    h = bearer(tok["reviewer"])
    assert c.get(f"/api/v1/performance/reviews/{assigned}", headers=h).status_code == 200
    todo = c.get("/api/v1/performance/reviews?scope=to-review", headers=h).json
    assert [r["id"] for r in todo] == [assigned]
    scored = c.patch(f"/api/v1/performance/reviews/{assigned}", headers=h, json={"score": 4.5})
    assert scored.status_code == 200 and scored.json["score"] == 4.5
    assert c.get(f"/api/v1/performance/reviews/{unassigned}", headers=bearer(admin)).status_code == 200
