"""Manual entries and approved corrections leave one audit row with the day before and after."""

from datetime import datetime, timedelta

from app.extensions import db
from app.models import AttendanceRecord, AuditLog
from tests.helpers import tenant
from tests.manual_attendance_helpers import post_manual, seed_day, stored_days, today
from tests.self_service_helpers import call, people  # noqa: F401

FIELDS = {"checkIn", "checkOut", "status", "hours", "overtime", "lateMin", "source", "note"}


def _trail(app, action="attendance.manual_entry"):
    with app.app_context():
        return [{"actor": row.actor_id, "role": row.actor_role, "org": row.organisation_id,
                 "resource": row.resource_id, "summary": row.summary, "meta": row.meta}
                for row in db.session.query(AuditLog).filter_by(action=action)
                .order_by(AuditLog.id)]


def _record(app):
    with app.app_context():
        return db.session.query(AttendanceRecord).one()


def test_new_entry_is_audited_once_with_no_before(app, people):
    saved = post_manual(people, today(app) - timedelta(days=3),
                        note="  Reader failed  ").get_json()["record"]
    [row] = _trail(app)
    with app.app_context():
        company = tenant().id
    assert (row["actor"], row["role"], row["org"], row["resource"]) == (
        people["users"]["hr"], "hr_manager", company, str(saved["id"]))
    assert row["meta"]["before"] is None and row["meta"]["reason"] == "Reader failed"
    assert row["meta"]["after"] == {field: saved[field] for field in FIELDS}
    assert row["meta"]["after"]["note"] == "Reader failed" and " added " in row["summary"]


def test_overwrites_keep_every_old_value_and_clear_the_approval(app, people):
    day = today(app) - timedelta(days=3)
    seed_day(app, people, day)
    with app.app_context():
        record = db.session.query(AttendanceRecord).one()
        record.late_minutes, record.source = 5, "correction"
        record.regularised_by_id = people["users"]["ops_manager"]
        record.approved_at = datetime.now()
        db.session.commit()
    post_manual(people, day, checkIn="09:30", checkOut="18:00", note="Client visit")
    first = _trail(app)[0]
    assert first["meta"]["before"] == {
        "checkIn": "08:00", "checkOut": "17:00", "status": "Present", "hours": 9.0,
        "overtime": 1.0, "lateMin": 5, "source": "correction", "note": "Original"}
    assert first["meta"]["after"] == {
        "checkIn": "09:30", "checkOut": "18:00", "status": "Late", "hours": 8.5,
        "overtime": 0.5, "lateMin": 75, "source": "manual", "note": "Client visit"}
    assert " overwrote " in first["summary"]
    record = _record(app)
    assert (record.approved_at, record.regularised_by_id) == (None, people["users"]["hr"])
    post_manual(people, day, status="Remote", note="Worked from home")
    trail = _trail(app)
    assert len(trail) == 2 and trail[0] == first  # the earlier row is never rewritten
    assert trail[1]["meta"]["before"] == first["meta"]["after"]
    assert trail[1]["meta"]["after"]["status"] == "Remote"


def test_refused_entries_write_no_audit_row_and_change_nothing(app, people):
    day = today(app) - timedelta(days=3)
    seed_day(app, people, day)
    before = stored_days(app, people)
    assert post_manual(people, day, checkIn="09:00", checkOut="08:00").status_code == 422
    assert post_manual(people, day, employee="hr").status_code == 403
    assert post_manual(people, day, who="outsider").status_code == 404
    assert _trail(app) == [] and stored_days(app, people) == before


def test_audit_rows_stay_in_their_company_and_meta_is_not_served(app, people):
    post_manual(people, today(app) - timedelta(days=3))
    query = "/admin/audit-logs?action=attendance.manual_entry"
    [item] = call(people, "hr", "get", query).get_json()["items"]
    assert "meta" not in item  # exposing meta is deferred to Stage 2D
    assert call(people, "outsider", "get", query).get_json()["items"] == []


def test_correction_approval_audits_the_same_eight_fields(app, people):
    day = today(app) - timedelta(days=2)
    seed_day(app, people, day)
    body = {"date": day.isoformat(), "kind": "wrong_time", "checkOut": "18:00",
            "reason": "Left later than recorded"}
    correction = call(people, "staff", "post", "/attendance/corrections", json=body).get_json()
    call(people, "hr", "post", f"/attendance/corrections/{correction['id']}/decision",
         json={"decision": "approve"})
    [row] = _trail(app, "attendance.correction_approved")
    before, after = row["meta"]["before"], row["meta"]["after"]
    assert set(before) == set(after) == FIELDS
    assert (before["checkOut"], before["hours"], before["source"]) == ("17:00", 9.0, "web")
    assert (after["checkOut"], after["hours"], after["overtime"], after["source"]) == (
        "18:00", 10.0, 2.0, "correction")
