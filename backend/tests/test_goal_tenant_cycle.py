"""A goal can only ever belong to a review cycle of its own tenant, on create and on update."""

from datetime import date

import pytest

from app.core.errors import ValidationError
from app.core.permissions import Principal
from app.extensions import db
from app.models import Goal, ReviewCycle
from app.services import performance_service
from tests.helpers import add_employee, add_user, bearer, tenant, token_for


def _cycle(org, name):
    cycle = ReviewCycle(organisation_id=org.id, name=name, starts_on=date(2026, 1, 1),
                        ends_on=date(2026, 6, 30), is_active=True)
    db.session.add(cycle)
    db.session.flush()
    return cycle


def _setup():
    """HR and a staff member in tenant A, an active cycle in each tenant."""
    org_a, org_b = tenant(), tenant("tenant-b")
    hr = add_user(org_a, "hr@cycles.test", "hr_manager", add_employee(org_a, "HR-C"))
    staff = add_employee(org_a, "STAFF-C")
    own, foreign = _cycle(org_a, "A first half"), _cycle(org_b, "B first half")
    db.session.commit()
    return hr, staff.id, own.id, foreign.id


def test_service_refuses_a_cycle_from_another_tenant(app, client):
    with app.app_context():
        hr, staff, _, foreign = _setup()
        principal = Principal(user=hr, employee=hr.employee)
        with pytest.raises(ValidationError):
            performance_service.create_goal(principal, {
                "title": "Cross-tenant goal", "employee_id": staff, "cycle_id": foreign})
        db.session.rollback()
        assert db.session.query(Goal).count() == 0


def test_service_accepts_a_cycle_from_the_same_tenant(app, client):
    with app.app_context():
        hr, staff, own, _ = _setup()
        principal = Principal(user=hr, employee=hr.employee)
        made = performance_service.create_goal(principal, {
            "title": "Own-cycle goal", "employee_id": staff, "cycle_id": own})
        assert db.session.get(Goal, made["id"]).cycle_id == own


def test_api_refuses_a_foreign_cycle_on_create(app, client):
    c = client[0]
    with app.app_context():
        hr, staff, _, foreign = _setup()
        token = token_for(hr)
    for path in ("/api/v1/performance/goals", f"/api/v1/employees/{staff}/goals"):
        made = c.post(path, headers=bearer(token),
                      json={"title": "API goal", "employeeRef": staff, "cycleId": foreign})
        # A cycle of another tenant is refused, never silently swapped for the active one.
        assert made.status_code == 422, made.get_json()
        assert "cycleId" in made.get_json()["errors"]
        with app.app_context():
            assert db.session.query(Goal).count() == 0


def test_update_never_moves_a_goal_to_another_cycle_tenant_or_owner(app, client):
    c = client[0]
    with app.app_context():
        hr, staff, own, foreign = _setup()
        token, principal = token_for(hr), Principal(user=hr, employee=hr.employee)
        gid = performance_service.create_goal(principal, {
            "title": "Fixed goal", "employee_id": staff})["id"]
        # Even a payload that reaches the service directly cannot change these fields.
        performance_service.update_goal(principal, gid, {
            "cycle_id": foreign, "organisation_id": tenant("tenant-b").id,
            "employee_id": hr.employee_id, "title": "Renamed goal"})
    edit = c.patch(f"/api/v1/performance/goals/{gid}", headers=bearer(token),
                   json={"cycleId": foreign, "progress": 40})
    assert edit.status_code == 200, edit.get_json()
    with app.app_context():
        goal = db.session.get(Goal, gid)
        assert (goal.cycle_id, goal.organisation_id, goal.employee_id) == (
            own, tenant().id, staff)
        assert (goal.title, goal.progress) == ("Renamed goal", 40)
