"""HR-controlled details change only through an approved request."""

from app.extensions import db
from app.models import AuditLog, Employee
from tests.self_service_helpers import call, notified, people  # noqa: F401

KRA = "A123456789Z"


def _request(people, who="staff", field="kraPin", value=KRA):
    return call(people, who, "post", "/profile-change-requests",
                json={"field": field, "value": value, "reason": "New PIN issued"})


def _decide(people, who, request_id, decision="approve"):
    return call(people, who, "post", f"/profile-change-requests/{request_id}/decision",
                json={"decision": decision})


def _kra(app, people, who="staff"):
    with app.app_context():
        return db.session.get(Employee, people["employees"][who]).kra_pin


def test_request_waits_for_hr_and_is_applied_on_approval(app, people):
    response = _request(people)
    assert response.status_code == 201 and response.get_json()["field"] == "kraPin"
    assert _kra(app, people) is None
    assert "Profile change requested" in notified(app, people, "hr")
    assert _decide(people, "hr", response.get_json()["id"]).get_json()["status"] == "Approved"
    assert _kra(app, people) == KRA
    assert "Profile change approved" in notified(app, people, "staff")


def test_fields_outside_the_list_and_invalid_values_are_refused(people):
    assert _request(people, field="basicSalary", value=999999).status_code == 422
    assert _request(people, field="dob", value="not-a-date").status_code == 422
    assert _request(people).status_code == 201
    assert _request(people).status_code == 422  # one pending request per field


def test_only_hr_decides_and_never_for_their_own_record(people):
    staff_request = _request(people).get_json()["id"]
    for who in ("staff", "ops_manager", "colleague"):
        assert _decide(people, who, staff_request).status_code == 403
    assert _decide(people, "outsider", staff_request).status_code == 404
    own = _request(people, who="hr").get_json()["id"]
    assert _decide(people, "hr", own).status_code == 403


def test_rejection_and_cancellation_leave_the_record_unchanged(app, people):
    rejected = _request(people).get_json()["id"]
    assert _decide(people, "hr", rejected, "reject").get_json()["status"] == "Rejected"
    pending = _request(people, field="bankAccount", value="0123456789").get_json()["id"]
    assert call(people, "colleague", "post",
                f"/profile-change-requests/{pending}/cancel").status_code == 404
    assert call(people, "staff", "post",
                f"/profile-change-requests/{pending}/cancel").get_json()["status"] == "Cancelled"
    assert _kra(app, people) is None


def test_lists_are_scoped_and_audit_never_holds_the_values(app, people):
    _request(people, field="bankAccount", value="0123456789")
    assert len(call(people, "staff", "get", "/profile-change-requests").get_json()) == 1
    assert call(people, "colleague", "get", "/profile-change-requests").get_json() == []
    assert len(call(people, "hr", "get", "/profile-change-requests").get_json()) == 1
    with app.app_context():
        summaries = " ".join(row.summary or "" for row in db.session.query(AuditLog))
    assert "0123456789" not in summaries
