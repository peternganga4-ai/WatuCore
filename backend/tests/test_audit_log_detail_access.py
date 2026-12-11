"""GET /admin/audit-logs/<id>: company audit viewers only, own company only, and the
existing audit endpoints still never serve stored meta."""

from datetime import timedelta

from tests.audit_detail_helpers import DAY, add_row, audit_people, detail, last_id  # noqa: F401
from tests.manual_attendance_helpers import post_manual, today
from tests.self_service_helpers import call, people  # noqa: F401

MANUAL = "attendance.manual_entry"
LIST_FIELDS = {"id", "actor", "actorId", "role", "action", "resource", "resourceId",
               "summary", "ip", "status", "time"}


def _manual_row(app, people):
    assert post_manual(people, today(app) - timedelta(days=3)).status_code == 200
    return last_id(app, MANUAL)


def test_company_audit_viewers_read_their_own_rows(app, audit_people):
    log_id = _manual_row(app, audit_people)
    for who in ("hr", "admin"):
        response = detail(audit_people, who, log_id)
        assert response.status_code == 200
        body = response.get_json()
        assert set(body) == LIST_FIELDS | {"details"} and body["id"] == log_id
        assert body["details"]["after"]["checkIn"] == "08:00"


def test_other_roles_are_refused(app, audit_people):
    log_id = _manual_row(app, audit_people)
    for who in ("ops_manager", "payroll", "staff"):
        assert detail(audit_people, who, log_id).status_code == 403


def test_other_companies_and_the_platform_get_not_found(app, audit_people):
    log_id = _manual_row(app, audit_people)
    platform_row = add_row(app, MANUAL, {"before": None, "after": DAY, "reason": "x"},
                           company=False)
    assert detail(audit_people, "outsider", log_id).status_code == 404
    assert detail(audit_people, "platform", log_id).status_code == 404
    assert detail(audit_people, "platform", platform_row).status_code == 404
    assert detail(audit_people, "hr", platform_row).status_code == 404
    assert detail(audit_people, "hr", 999_999).status_code == 404


def test_existing_endpoints_still_hide_meta(app, audit_people):
    _manual_row(app, audit_people)
    listed = call(audit_people, "hr", "get", "/admin/audit-logs").get_json()
    assert set(listed) == {"items", "pagination"}
    for who, path in (("hr", "/dashboard/activity"), ("platform", "/platform/audit-logs")):
        items = call(audit_people, who, "get", path).get_json()
        assert any(item["action"] == MANUAL for item in items)
        assert all(set(item) == LIST_FIELDS for item in items)
    assert all(set(item) == LIST_FIELDS for item in listed["items"])
    assert any(item["action"] == MANUAL for item in listed["items"])


def test_existing_endpoints_keep_their_access_rules(app, audit_people):
    _manual_row(app, audit_people)
    for who in ("ops_manager", "payroll", "staff"):
        for path in ("/admin/audit-logs", "/admin/audit-summary"):
            assert call(audit_people, who, "get", path).status_code == 403
        assert call(audit_people, who, "get", "/dashboard/activity").get_json() == []
    for who in ("hr", "admin", "outsider"):
        assert call(audit_people, who, "get", "/platform/audit-logs").status_code == 403
    outsider = call(audit_people, "outsider", "get", "/admin/audit-logs").get_json()
    assert outsider["items"] == []
    platform = call(audit_people, "platform", "get", "/admin/audit-logs").get_json()
    assert all(item["action"] != MANUAL for item in platform["items"])
