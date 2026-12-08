"""A Completed review is final: results and status are locked (409); comments and reads remain."""

from datetime import date, datetime

import pytest

from app.extensions import db
from app.models import PerformanceReview, ReviewCycle
from tests.helpers import add_employee, add_user, bearer, tenant, token_for

REVIEWS = "/api/v1/performance/reviews"
DONE_AT = datetime(2026, 7, 1, 9, 30)
FINAL = ("Completed", 4.0, "Solid work", DONE_AT)
RESULTS = [{"score": 0}, {"score": 3}, {"feedback": "Changed"}, {"feedback": ""},
           {"competencies": {}}]


def _review(app, status="Completed"):
    """A staff review assigned to their manager, plus headers for every role involved."""
    with app.app_context():
        org = tenant()
        cycle = ReviewCycle(organisation_id=org.id, name="H1 2026", is_active=True,
                            starts_on=date(2026, 1, 1), ends_on=date(2026, 6, 30))
        staff, mgr, hr, other = (add_employee(org, f"CL-{w}") for w in ("ST", "MG", "HR", "OT"))
        logins = {"staff": add_user(org, "staff@lock.test", "employee", staff),
                  "mgr": add_user(org, "mgr@lock.test", "dept_manager", mgr),
                  "hr": add_user(org, "hr@lock.test", "hr_manager", hr),
                  "other": add_user(org, "other@lock.test", "employee", other)}
        db.session.add(cycle)
        db.session.flush()
        done = status == "Completed"
        review = PerformanceReview(organisation_id=org.id, cycle_id=cycle.id, status=status,
                                   employee_id=staff.id, reviewer_id=mgr.id, score=4,
                                   feedback="Solid work", completed_at=DONE_AT if done else None)
        db.session.add(review)
        db.session.commit()
        return review.id, {who: bearer(token_for(user)) for who, user in logins.items()}


def _stored(app, review_id):
    with app.app_context():
        review = db.session.get(PerformanceReview, review_id)
        return review.status, float(review.score), review.feedback, review.completed_at


@pytest.mark.parametrize("change", RESULTS, ids=repr)
@pytest.mark.parametrize("who", ["mgr", "hr", "admin"])
def test_results_on_a_completed_review_are_locked(app, client, who, change):
    review_id, heads = _review(app)
    head = bearer(client[1]) if who == "admin" else heads[who]
    response = client[0].patch(f"{REVIEWS}/{review_id}", headers=head, json=change)
    assert response.status_code == 409, response.get_json()
    assert _stored(app, review_id) == FINAL


@pytest.mark.parametrize("who", ["hr", "admin"])
def test_completing_again_is_refused_and_keeps_the_completion_time(app, client, who):
    review_id, heads = _review(app)
    head = bearer(client[1]) if who == "admin" else heads[who]
    response = client[0].patch(f"{REVIEWS}/{review_id}", headers=head, json={"status": "Completed"})
    assert response.status_code == 409, response.get_json()
    assert _stored(app, review_id) == FINAL


@pytest.mark.parametrize("who", ["staff", "other"])
def test_security_refusals_keep_priority_over_the_lock(app, client, who):
    review_id, heads = _review(app)
    response = client[0].patch(f"{REVIEWS}/{review_id}", headers=heads[who], json={"score": 5})
    assert response.status_code == 403, response.get_json()
    assert _stored(app, review_id) == FINAL


def test_comments_and_reads_still_work_on_a_completed_review(app, client):
    review_id, heads = _review(app)
    comment = client[0].patch(f"{REVIEWS}/{review_id}", headers=heads["staff"],
                              json={"employeeComment": "Thanks for the feedback"})
    assert comment.status_code == 200 and comment.get_json()["employeeComment"]
    assert _stored(app, review_id) == FINAL
    for who in ("staff", "mgr", "hr"):
        read = client[0].get(f"{REVIEWS}/{review_id}", headers=heads[who])
        assert read.status_code == 200 and read.get_json()["status"] == "Completed", who


def test_unfinished_reviews_stay_editable_until_completed(app, client):
    review_id, heads = _review(app, status="Reviewed")
    url = f"{REVIEWS}/{review_id}"
    assert client[0].patch(url, headers=heads["mgr"], json={"score": 2}).status_code == 200
    finish = client[0].patch(url, headers=heads["hr"], json={"status": "Completed"})
    assert finish.status_code == 200
    assert _stored(app, review_id)[:2] == ("Completed", 2.0)
    assert client[0].patch(url, headers=heads["mgr"], json={"score": 5}).status_code == 409
