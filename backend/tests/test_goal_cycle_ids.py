"""Malformed or out-of-range cycle ids are a clean 422 and never reach the database."""

from datetime import date

import pytest

from app.core.errors import ValidationError
from app.core.permissions import Principal
from app.extensions import db
from app.models import Goal, ReviewCycle
from app.services import performance_service
from app.services.performance_service.cycles import INT_COLUMN_MAX, tenant_cycle
from tests.helpers import add_employee, add_user, tenant

MALFORMED = ["5", "abc", "", 0, -1, 1.5, True, False, None, INT_COLUMN_MAX + 1, 2**40, [1], {}]


def _own_cycle():
    org = tenant()
    cycle = ReviewCycle(organisation_id=org.id, name="Own half", starts_on=date(2026, 1, 1),
                        ends_on=date(2026, 6, 30), is_active=True)
    db.session.add(cycle)
    db.session.commit()
    return org.id, cycle.id


@pytest.mark.parametrize("bad_id", MALFORMED, ids=repr)
def test_malformed_ids_are_refused_before_any_query(app, client, monkeypatch, bad_id):
    with app.app_context():
        org_id, _ = _own_cycle()

        def no_query(*_args, **_kwargs):
            raise AssertionError("a malformed cycle id reached the database")

        monkeypatch.setattr(db.session, "query", no_query)
        with pytest.raises(ValidationError) as refused:
            tenant_cycle(org_id, bad_id)
        assert refused.value.status_code == 422
        assert "cycleId" in refused.value.errors


def test_boundary_ids_are_looked_up_safely(app, client):
    with app.app_context():
        org_id, own = _own_cycle()
        assert tenant_cycle(org_id, own).id == own
        # The largest storable id is valid input; it simply matches no cycle here.
        with pytest.raises(ValidationError):
            tenant_cycle(org_id, INT_COLUMN_MAX)


@pytest.mark.parametrize("bad_id", [0, "", "7", -3, INT_COLUMN_MAX + 1], ids=repr)
def test_create_goal_rejects_a_supplied_but_malformed_cycle_id(app, client, bad_id):
    with app.app_context():
        _own_cycle()
        hr = add_user(tenant(), "hr@ids.test", "hr_manager", add_employee(tenant(), "HR-I"))
        db.session.commit()
        principal = Principal(user=hr, employee=hr.employee)
        with pytest.raises(ValidationError):
            performance_service.create_goal(principal, {
                "title": "Malformed cycle", "employee_id": hr.employee_id, "cycle_id": bad_id})
        db.session.rollback()
        assert db.session.query(Goal).count() == 0


def test_an_absent_cycle_id_still_uses_the_active_cycle(app, client):
    with app.app_context():
        _, own = _own_cycle()
        hr = add_user(tenant(), "hr@ids.test", "hr_manager", add_employee(tenant(), "HR-I"))
        db.session.commit()
        principal = Principal(user=hr, employee=hr.employee)
        for payload in ({}, {"cycle_id": None}):
            made = performance_service.create_goal(principal, {
                "title": "Active cycle goal", "employee_id": hr.employee_id, **payload})
            assert db.session.get(Goal, made["id"]).cycle_id == own
