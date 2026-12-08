"""Nobody reviews, scores or finalises their own performance, whatever their role."""

from datetime import date

from app.extensions import db
from app.models import PerformanceReview, ReviewCycle
from tests.helpers import add_employee, add_user, bearer, tenant, token_for

REVIEWS = "/api/v1/performance/reviews"
OWN = "You cannot review or score your own performance."


def _setup(app):
    """HR, a manager and their direct report in tenant A, plus an active review cycle."""
    with app.app_context():
        org = tenant()
        db.session.add(ReviewCycle(organisation_id=org.id, name="H1 2026", is_active=True,
                                   starts_on=date(2026, 1, 1), ends_on=date(2026, 6, 30)))
        hr, mgr = add_employee(org, "SR-HR"), add_employee(org, "SR-MGR")
        staff = add_employee(org, "SR-STAFF", manager_id=mgr.id)
        logins = {"hr": add_user(org, "hr@sr.test", "hr_manager", hr),
                  "mgr": add_user(org, "mgr@sr.test", "dept_manager", mgr),
                  "staff": add_user(org, "staff@sr.test", "employee", staff)}
        db.session.commit()
        heads = {who: bearer(token_for(user)) for who, user in logins.items()}
        return heads, {"hr": hr.id, "mgr": mgr.id, "staff": staff.id}


def _review(c, head, employee, **extra):
    made = c.post(REVIEWS, headers=head, json={"employeeRef": employee, **extra})
    assert made.status_code == 201, made.get_json()
    return made.get_json()["id"]


def _stored(app, review_id):
    with app.app_context():
        review = db.session.get(PerformanceReview, review_id)
        return review.score, review.status, review.employee_comment


def test_hr_cannot_create_their_own_review_with_results(app, client):
    c, (h, ids) = client[0], _setup(app)
    # Supplied counts, not truthy: a score of 0 and empty feedback are still results.
    for results in ({"score": 0}, {"feedback": ""}, {"competencies": {"Ownership": 5}}):
        made = c.post(REVIEWS, headers=h["hr"], json={"employeeRef": ids["hr"], **results})
        assert (made.status_code, made.get_json()["message"]) == (403, OWN), results
    with app.app_context():
        assert db.session.query(PerformanceReview).count() == 0


def test_hr_cannot_score_or_finalise_their_own_pending_review(app, client):
    c, (h, ids) = client[0], _setup(app)
    own = _review(c, h["hr"], ids["hr"])  # a pending review of oneself is allowed
    assert _stored(app, own) == (None, "Pending", None)
    for change in ({"score": 4}, {"feedback": "Great"}, {"status": "Completed"}):
        edit = c.patch(f"{REVIEWS}/{own}", headers=h["hr"], json=change)
        assert (edit.status_code, edit.get_json()["message"]) == (403, OWN), change
    assert _stored(app, own) == (None, "Pending", None)


def test_nobody_is_assigned_as_their_own_reviewer(app, client):
    c, (h, ids) = client[0], _setup(app)
    made = c.post(REVIEWS, headers=h["hr"], json={"employeeRef": ids["staff"],
                                                  "reviewerRef": ids["staff"]})
    assert made.status_code == 422 and "reviewerRef" in made.get_json()["errors"]


def test_old_self_assigned_review_still_cannot_be_self_scored(app, client):
    c, (h, ids) = client[0], _setup(app)
    with app.app_context():
        cycle = db.session.query(ReviewCycle).one()
        row = PerformanceReview(organisation_id=cycle.organisation_id, cycle_id=cycle.id,
                                employee_id=ids["staff"], reviewer_id=ids["staff"])
        db.session.add(row)
        db.session.commit()
        row_id = row.id
    assert c.patch(f"{REVIEWS}/{row_id}", headers=h["staff"], json={"score": 5}).status_code == 403
    assert _stored(app, row_id)[0] is None


def test_legitimate_reviewers_comments_and_reads_still_work(app, client):
    c, (h, ids) = client[0], _setup(app)
    staff_review = _review(c, h["hr"], ids["staff"])  # the manager becomes the reviewer
    one = f"{REVIEWS}/{staff_review}"
    assert c.patch(one, headers=h["mgr"], json={"score": 3}).status_code == 200
    assert c.patch(one, headers=h["hr"], json={"score": 4}).status_code == 200
    done = c.patch(one, headers=h["hr"], json={"status": "Completed"})
    assert done.status_code == 200 and done.get_json()["status"] == "Completed"
    comment = c.patch(one, headers=h["staff"], json={"employeeComment": "Fair review"})
    assert comment.status_code == 200
    assert _stored(app, staff_review) == (4.0, "Completed", "Fair review")
    assert c.get(one, headers=h["staff"]).status_code == 200
    mine = c.get(f"{REVIEWS}?scope=mine", headers=h["staff"]).get_json()
    assert [row["id"] for row in mine] == [staff_review]
    assert c.get("/api/v1/performance/me", headers=h["staff"]).status_code == 200
    # HR's own review is scored and finalised by other authorised people.
    hr_review = _review(c, bearer(client[1]), ids["hr"], reviewerRef=ids["mgr"])
    assert c.patch(f"{REVIEWS}/{hr_review}", headers=h["mgr"], json={"score": 5}).status_code == 200
    assert c.patch(f"{REVIEWS}/{hr_review}", headers=bearer(client[1]),
                   json={"status": "Completed"}).status_code == 200
