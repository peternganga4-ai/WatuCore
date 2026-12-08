"""A review counts only the goals of its own cycle; goals without a cycle count nowhere."""

from datetime import date

from app.extensions import db
from app.models import Goal, PerformanceReview, ReviewCycle
from app.services.performance_service.goal_counts import cycle_goal_counts
from tests.helpers import add_employee, add_user, bearer, tenant, token_for

PERF = "/api/v1/performance"


def _setup(app, goals):
    """HR, one staff member, H1 and H2 cycles, and `goals` as (cycle, status) pairs."""
    with app.app_context():
        org = tenant()
        h1 = ReviewCycle(organisation_id=org.id, name="H1 2026", is_active=True,
                         starts_on=date(2026, 1, 1), ends_on=date(2026, 6, 30))
        h2 = ReviewCycle(organisation_id=org.id, name="H2 2026", is_active=True,
                         starts_on=date(2026, 7, 1), ends_on=date(2026, 12, 31))
        db.session.add_all([h1, h2])
        hr = add_user(org, "hr@counts.test", "hr_manager", add_employee(org, "GC-HR"))
        staff = add_employee(org, "GC-STAFF")
        db.session.flush()
        cycles = {"H1": h1.id, "H2": h2.id, None: None}
        for number, (cycle, status) in enumerate(goals):
            db.session.add(Goal(organisation_id=org.id, employee_id=staff.id, status=status,
                                cycle_id=cycles[cycle], title=f"Goal {number}"))
        db.session.commit()
        return bearer(token_for(hr)), staff.id, h1.id, h2.id


def _counts(app, staff, cycle):
    with app.app_context():
        review = db.session.query(PerformanceReview).filter_by(
            employee_id=staff, cycle_id=cycle).one()
        return review.goals_total, review.goals_met


def test_h1_goals_are_excluded_from_an_h2_review_at_creation(app, client):
    c = client[0]
    head, staff, h1, h2 = _setup(app, [("H1", "Completed"), ("H1", "On Track"), ("H2", "On Track")])
    made = c.post(f"{PERF}/reviews", headers=head, json={"employeeRef": staff, "cycleId": h2})
    assert made.status_code == 201, made.get_json()
    assert (made.get_json()["goalsTotal"], made.get_json()["goalsMet"]) == (1, 0)
    # A score given at creation captures "met" for that cycle only.
    scored = c.post(f"{PERF}/reviews", headers=head,
                    json={"employeeRef": staff, "cycleId": h1, "score": 4})
    assert scored.status_code == 201, scored.get_json()
    assert (scored.get_json()["goalsTotal"], scored.get_json()["goalsMet"]) == (2, 1)


def test_h2_goals_are_excluded_from_an_h1_launch(app, client):
    c = client[0]
    head, staff, h1, h2 = _setup(app, [("H1", "On Track"), ("H2", "Completed"), ("H2", "At Risk")])
    for cycle in (h1, h2):
        launched = c.post(f"{PERF}/cycles/{cycle}/launch", headers=head)
        assert launched.status_code == 200, launched.get_json()
    assert _counts(app, staff, h1) == (1, 0)
    assert _counts(app, staff, h2) == (2, 0)


def test_completed_goals_count_only_in_their_own_cycle_when_scored(app, client):
    c = client[0]
    head, staff, h1, h2 = _setup(app, [
        ("H1", "Completed"), ("H1", "At Risk"),
        ("H2", "Completed"), ("H2", "Completed"), ("H2", "Cancelled")])
    for cycle in (h1, h2):
        c.post(f"{PERF}/cycles/{cycle}/launch", headers=head)
        with app.app_context():
            review_id = db.session.query(PerformanceReview.id).filter_by(
                employee_id=staff, cycle_id=cycle).scalar()
        scored = c.patch(f"{PERF}/reviews/{review_id}", headers=head, json={"score": 4})
        assert scored.status_code == 200, scored.get_json()
    assert _counts(app, staff, h1) == (2, 1)
    # A Cancelled goal still counts in the total, as before.
    assert _counts(app, staff, h2) == (3, 2)


def test_goals_without_a_cycle_count_in_no_review(app, client):
    c = client[0]
    head, staff, h1, h2 = _setup(app, [(None, "Completed"), (None, "On Track")])
    for cycle in (h1, h2):
        c.post(f"{PERF}/cycles/{cycle}/launch", headers=head)
        with app.app_context():
            review_id = db.session.query(PerformanceReview.id).filter_by(
                employee_id=staff, cycle_id=cycle).scalar()
        c.patch(f"{PERF}/reviews/{review_id}", headers=head, json={"score": 3})
        assert _counts(app, staff, cycle) == (0, 0)
    with app.app_context():
        assert cycle_goal_counts(tenant().id, staff, None) == (0, 0)
    # The goals still exist and stay listed; they simply belong to no review.
    listed = c.get(f"{PERF}/goals?employeeRef={staff}", headers=head).get_json()
    assert [goal["cycleId"] for goal in listed] == [None, None]
