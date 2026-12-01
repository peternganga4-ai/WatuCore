"""Attendance correction requests: ownership, review scope, original kept."""

from datetime import date, time, timedelta

from app.extensions import db
from app.models import AttendanceRecord, AuditLog
from tests.helpers import tenant
from tests.self_service_helpers import call, notified, people  # noqa: F401

YESTERDAY = date.today() - timedelta(days=1)


def _submit(people, who="staff", **extra):
    body = {"date": YESTERDAY.isoformat(), "kind": "missed_clock_out", "checkOut": "17:00",
            "reason": "Forgot to clock out", **extra}
    return call(people, who, "post", "/attendance/corrections", json=body)


def _decide(people, who, correction_id, decision="approve"):
    return call(people, who, "post", f"/attendance/corrections/{correction_id}/decision",
                json={"decision": decision})


def test_submission_is_validated_and_duplicates_refused(people):
    assert _submit(people, date=(date.today() + timedelta(days=1)).isoformat()).status_code == 422
    assert _submit(people, date=(date.today() - timedelta(days=90)).isoformat()).status_code == 422
    assert _submit(people, checkOut=None).status_code == 422
    assert _submit(people, kind="wrong_time", checkIn="09:00", checkOut="08:00").status_code == 422
    assert _submit(people).status_code == 201
    assert _submit(people).status_code == 409


def test_reviewers_are_hr_or_the_same_department_manager_never_self(app, people):
    correction_id = _submit(people).get_json()["id"]
    assert "Attendance correction requested" in notified(app, people, "ops_manager")
    assert "Attendance correction requested" not in notified(app, people, "sales_manager")
    for who in ("staff", "colleague", "sales_manager"):
        assert _decide(people, who, correction_id).status_code == 403
    assert _decide(people, "outsider", correction_id).status_code == 404
    assert _decide(people, "ops_manager", correction_id).get_json()["status"] == "Approved"


def test_approval_updates_the_day_and_keeps_the_original(app, people):
    with app.app_context():
        db.session.add(AttendanceRecord(organisation_id=tenant().id,
                                        employee_id=people["employees"]["staff"],
                                        work_date=YESTERDAY, check_in=time(9, 30), status="Late",
                                        late_minutes=75))
        db.session.commit()
    correction_id = _submit(people, kind="incorrect_lateness", checkIn="08:00",
                            checkOut="17:00").get_json()["id"]
    result = _decide(people, "hr", correction_id).get_json()
    assert result["original"] == {"checkIn": "09:30", "checkOut": None, "status": "Late"}
    with app.app_context():
        record = db.session.query(AttendanceRecord).filter_by(work_date=YESTERDAY).one()
        assert (record.check_in, record.status, record.late_minutes) == (time(8, 0), "Present", 0)
        assert float(record.hours_worked) == 9.0 and record.source == "correction"
        trail = db.session.query(AuditLog).filter_by(
            action="attendance.correction_approved").one()
        assert trail.meta["before"]["checkIn"] == "09:30"
    assert "Attendance correction approved" in notified(app, people, "staff")


def test_rejection_leaves_the_record_untouched(app, people):
    correction_id = _submit(people).get_json()["id"]
    assert _decide(people, "hr", correction_id, "reject").get_json()["status"] == "Rejected"
    with app.app_context():
        assert db.session.query(AttendanceRecord).filter_by(work_date=YESTERDAY).count() == 0
    assert _decide(people, "hr", correction_id).status_code == 422


def test_only_the_requester_cancels_and_lists_are_scoped(people):
    correction_id = _submit(people).get_json()["id"]
    path = f"/attendance/corrections/{correction_id}/cancel"
    assert call(people, "colleague", "post", path).status_code == 404
    seen = {who: [row["id"] for row in call(people, who, "get", "/attendance/corrections")
                  .get_json()] for who in ("staff", "colleague", "ops_manager", "sales_manager")}
    assert seen == {"staff": [correction_id], "colleague": [], "ops_manager": [correction_id],
                    "sales_manager": []}
    assert call(people, "staff", "post", path).get_json()["status"] == "Cancelled"
