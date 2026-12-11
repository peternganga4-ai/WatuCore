"""Audit details serve only allow-listed actions and keys; anything else is details None."""

from datetime import timedelta

from app.models import AuditLog
from app.services.audit_details import details_for
from tests.audit_detail_helpers import DAY, add_row, audit_people, detail, last_id  # noqa: F401
from tests.manual_attendance_helpers import post_manual, seed_day, today
from tests.self_service_helpers import call, category_id, people, upload  # noqa: F401

MANUAL, APPROVED = "attendance.manual_entry", "attendance.correction_approved"


def _details(people, log_id):
    response = detail(people, "hr", log_id)
    assert response.status_code == 200
    return response.get_json()["details"]


def _correction(app, people, decision):
    day = today(app) - timedelta(days=2)
    seed_day(app, people, day)
    body = {"date": day.isoformat(), "kind": "wrong_time", "checkOut": "18:00",
            "reason": "Left later than recorded"}
    made = call(people, "staff", "post", "/attendance/corrections", json=body).get_json()
    call(people, "hr", "post", f"/attendance/corrections/{made['id']}/decision",
         json={"decision": decision})
    return last_id(app, {"approve": APPROVED, "reject": "attendance.correction_rejected"}[decision])


def test_new_manual_entry_serves_no_before_and_the_trimmed_reason(app, audit_people):
    post_manual(audit_people, today(app) - timedelta(days=3), note="  Reader failed  ")
    details = _details(audit_people, last_id(app, MANUAL))
    assert details["before"] is None and details["reason"] == "Reader failed"
    assert set(details) == {"before", "after", "reason"} and set(details["after"]) == set(DAY)
    assert (details["after"]["checkIn"], details["after"]["hours"]) == ("08:00", 9.0)


def test_overwrite_serves_the_real_previous_day(app, audit_people):
    day = today(app) - timedelta(days=4)
    seed_day(app, audit_people, day)
    post_manual(audit_people, day, checkIn="09:00", checkOut="18:00", note="Wrong times")
    details = _details(audit_people, last_id(app, MANUAL))
    before = details["before"]
    assert set(before) == set(DAY) and (before["checkIn"], before["note"]) == ("08:00", "Original")
    assert (before["hours"], before["overtime"], before["status"]) == (9.0, 1.0, "Present")
    assert details["after"]["checkIn"] == "09:00" and details["reason"] == "Wrong times"


def test_approved_correction_serves_before_and_after_only(app, audit_people):
    details = _details(audit_people, _correction(app, audit_people, "approve"))
    assert set(details) == {"before", "after"}
    assert (details["before"]["checkOut"], details["after"]["checkOut"]) == ("17:00", "18:00")


def test_actions_outside_the_allow_list_serve_nothing(app, audit_people):
    assert _details(audit_people, _correction(app, audit_people, "reject")) is None
    upload(audit_people, "hr", "staff", category_id(audit_people, "Identity"))
    assert _details(audit_people, last_id(app, "document.uploaded")) is None
    shaped = {"before": DAY, "after": DAY, "reason": "Looks allowed"}
    assert _details(audit_people, add_row(app, "attendance.future_action", shaped)) is None
    assert _details(audit_people, add_row(app, MANUAL, None)) is None


def test_malformed_meta_serves_nothing(app, audit_people):
    missing = {key: value for key, value in DAY.items() if key != "lateMin"}
    for action, meta in (
        (MANUAL, "not a dict"), (MANUAL, ["before", "after"]), (MANUAL, {}),
        (MANUAL, {"before": None, "after": missing, "reason": "Short field"}),
        (MANUAL, {"before": None, "after": {**DAY, "hours": {"x": 1}}, "reason": "Nested"}),
        (MANUAL, {"before": None, "after": {**DAY, "hours": True}, "reason": "Boolean"}),
        (MANUAL, {"before": {**DAY, "lateMin": False}, "after": DAY, "reason": "Boolean"}),
        (MANUAL, {"before": None, "after": {**DAY, "note": ["a"]}, "reason": "Array"}),
        (MANUAL, {"before": None, "after": DAY, "reason": 42}),
        (MANUAL, {"before": None, "after": DAY}),
        (MANUAL, {"before": "yesterday", "after": DAY, "reason": "Bad before"}),
        (APPROVED, {"before": None, "after": DAY}),
        (APPROVED, {"before": DAY, "after": None}),
    ):
        assert _details(audit_people, add_row(app, action, meta)) is None, meta


def test_non_finite_numbers_serve_nothing_checked_in_memory():
    assert details_for(AuditLog(action=APPROVED, meta={"before": DAY, "after": DAY}))
    bad = [{**DAY, f: float(v)} for f in ("hours", "overtime") for v in ("nan", "inf", "-inf")]
    for odd in bad:
        for action, meta in ((MANUAL, {"before": None, "after": odd, "reason": "Bad"}),
                             (APPROVED, {"before": odd, "after": DAY})):
            assert details_for(AuditLog(action=action, meta=meta)) is None, meta


def test_extra_stored_keys_are_never_served(app, audit_people):
    leaky = {**DAY, "salary": 90000}
    meta = {"before": leaky, "after": leaky, "reason": "Fine", "token": "secret"}
    response = detail(audit_people, "hr", add_row(app, MANUAL, meta))
    body = response.get_json()
    assert set(body["details"]) == {"before", "after", "reason"}
    assert body["details"]["before"] == body["details"]["after"] == DAY
    assert "secret" not in response.get_data(as_text=True)
    assert "Secret-Agent" not in response.get_data(as_text=True) and "meta" not in body
