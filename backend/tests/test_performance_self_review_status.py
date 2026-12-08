"""A Completed review stays final: empty or no-op requests never reopen it or wipe comments."""

from datetime import date

import pytest

from app.extensions import db
from app.models import PerformanceReview, ReviewCycle
from tests.helpers import add_employee, add_user, bearer, tenant, token_for

REVIEWS = "/api/v1/performance/reviews"
KEPT = ("Completed", 4.0, "Solid work", "My view")


def _review(app, status="Completed"):
    """A scored review of a staff member, reviewed by their manager, plus every login's headers."""
    with app.app_context():
        org = tenant()
        cycle = ReviewCycle(organisation_id=org.id, name="H1 2026", is_active=True,
                            starts_on=date(2026, 1, 1), ends_on=date(2026, 6, 30))
        staff, mgr, hr = (add_employee(org, f"ST-{who}") for who in ("STAFF", "MGR", "HR"))
        logins = {"staff": add_user(org, "staff@status.test", "employee", staff),
                  "mgr": add_user(org, "mgr@status.test", "dept_manager", mgr),
                  "hr": add_user(org, "hr@status.test", "hr_manager", hr)}
        db.session.add(cycle)
        db.session.flush()
        review = PerformanceReview(organisation_id=org.id, cycle_id=cycle.id, employee_id=staff.id,
                                   reviewer_id=mgr.id, status=status, score=4,
                                   feedback="Solid work", employee_comment="My view")
        db.session.add(review)
        db.session.commit()
        return review.id, {who: bearer(token_for(user)) for who, user in logins.items()}


def _stored(app, review_id):
    with app.app_context():
        review = db.session.get(PerformanceReview, review_id)
        return review.status, float(review.score), review.feedback, review.employee_comment


@pytest.mark.parametrize("payload", [{}, {"employeeComment": ""}, {"employeeComment": "  "}],
                         ids=["empty", "blank-comment", "whitespace-comment"])
def test_reviewed_employee_cannot_reopen_or_wipe_their_completed_review(app, client, payload):
    review_id, heads = _review(app)
    response = client[0].patch(f"{REVIEWS}/{review_id}", headers=heads["staff"], json=payload)
    assert response.status_code == 200, response.get_json()
    assert _stored(app, review_id) == KEPT


def test_non_empty_comment_is_saved_without_reopening_the_review(app, client):
    review_id, heads = _review(app)
    response = client[0].patch(f"{REVIEWS}/{review_id}", headers=heads["staff"],
                               json={"employeeComment": "Updated view"})
    assert response.status_code == 200, response.get_json()
    assert _stored(app, review_id) == ("Completed", 4.0, "Solid work", "Updated view")


@pytest.mark.parametrize("who", ["mgr", "hr", "admin"])
def test_empty_patch_from_reviewers_leaves_a_completed_review_alone(app, client, who):
    review_id, heads = _review(app)
    head = bearer(client[1]) if who == "admin" else heads[who]
    response = client[0].patch(f"{REVIEWS}/{review_id}", headers=head, json={})
    assert response.status_code == 200, response.get_json()
    assert _stored(app, review_id) == KEPT


def test_reviews_still_in_progress_keep_their_existing_behaviour(app, client):
    review_id, heads = _review(app, status="Pending")
    # A reviewer touching an unfinished review still marks it In Progress, as before.
    client[0].patch(f"{REVIEWS}/{review_id}", headers=heads["mgr"], json={})
    assert _stored(app, review_id)[0] == "In Progress"
    scored = client[0].patch(f"{REVIEWS}/{review_id}", headers=heads["mgr"], json={"score": 5})
    assert scored.status_code == 200 and scored.get_json()["status"] == "Reviewed"
    done = client[0].patch(f"{REVIEWS}/{review_id}", headers=heads["hr"],
                           json={"status": "Completed"})
    assert done.status_code == 200 and done.get_json()["status"] == "Completed"
    # Self-review rules are unchanged: the reviewed employee still cannot score or finalise.
    for change in ({"score": 1}, {"status": "Completed"}):
        refused = client[0].patch(f"{REVIEWS}/{review_id}", headers=heads["staff"], json=change)
        assert refused.status_code == 403, change
