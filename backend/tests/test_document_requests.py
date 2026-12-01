"""HR document requests, missing-document tracking and review."""

from datetime import date, timedelta

from tests.self_service_helpers import call, category_id, notified, people, upload  # noqa: F401


def _request(people, category="Identity", **extra):
    body = {"employeeRef": people["employees"]["staff"],
            "categoryId": category_id(people, category), **extra}
    return call(people, "hr", "post", "/document-requests", json=body)


def test_request_notifies_the_employee_and_is_tracked_as_missing(app, people):
    response = _request(people, dueDate=date.today().isoformat())
    assert response.status_code == 201 and response.get_json()["status"] == "Requested"
    assert "Document requested" in notified(app, people, "staff")
    open_rows = call(people, "hr", "get", "/document-requests?open=1").get_json()
    assert [row["id"] for row in open_rows] == [response.get_json()["id"]]
    mine = call(people, "staff", "get", "/document-requests").get_json()
    assert len(mine) == 1
    assert call(people, "colleague", "get", "/document-requests").get_json() == []


def test_employee_answers_a_request_for_an_hr_only_category(people):
    request_id = _request(people).get_json()["id"]
    response = upload(people, "staff", "staff", category_id(people, "Identity"),
                      requestId=str(request_id))
    assert response.status_code == 201
    rows = call(people, "staff", "get", "/document-requests").get_json()
    assert rows[0]["status"] == "Submitted"


def test_approval_completes_and_rejection_reopens_the_request(app, people):
    request_id = _request(people).get_json()["id"]
    identity = category_id(people, "Identity")
    first = upload(people, "staff", "staff", identity, requestId=str(request_id)).get_json()
    rejected = call(people, "hr", "post", f"/documents/{first['id']}/review",
                    json={"decision": "reject", "note": "Blurred scan"})
    assert rejected.get_json()["status"] == "Rejected"
    assert call(people, "staff", "get", "/document-requests").get_json()[0]["status"] == "Requested"
    second = upload(people, "staff", "staff", identity, requestId=str(request_id)).get_json()
    call(people, "hr", "post", f"/documents/{second['id']}/review", json={"decision": "approve"})
    assert call(people, "staff", "get", "/document-requests").get_json()[0]["status"] == "Completed"
    assert "Document approved" in notified(app, people, "staff")


def test_only_hr_reviews_requests_or_cancels_and_never_their_own(people):
    certificate = category_id(people, "Certificate")
    own = upload(people, "hr", "hr", certificate).get_json()["id"]
    assert call(people, "hr", "post", f"/documents/{own}/review",
                json={"decision": "approve"}).status_code == 403
    staff_doc = upload(people, "staff", "staff", certificate).get_json()["id"]
    for who in ("staff", "ops_manager"):
        assert call(people, who, "post", f"/documents/{staff_doc}/review",
                    json={"decision": "approve"}).status_code in (403, 404)
    assert call(people, "staff", "post", "/document-requests",
                json={"employeeRef": people["employees"]["staff"],
                      "categoryId": certificate}).status_code == 403
    request_id = _request(people).get_json()["id"]
    assert call(people, "staff", "post",
                f"/document-requests/{request_id}/cancel").status_code == 403
    assert call(people, "hr", "post",
                f"/document-requests/{request_id}/cancel").get_json()["status"] == "Cancelled"


def test_requests_cannot_target_another_tenant_or_the_past(people):
    body = {"employeeRef": people["employees"]["outsider"],
            "categoryId": category_id(people, "Identity")}
    assert call(people, "hr", "post", "/document-requests", json=body).status_code == 404
    past = (date.today() - timedelta(days=1)).isoformat()
    assert _request(people, dueDate=past).status_code == 422
