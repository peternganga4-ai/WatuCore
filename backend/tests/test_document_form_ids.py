"""Upload form ids (categoryId, requestId, replaces) are checked before any database lookup."""

import os

from tests.self_service_helpers import call, category_id, people, upload  # noqa: F401

BAD_IDS = ("abc", "1.5", "-1", "0", "1e3", " 12abc", "0x1F", "99999999999", "١٢", "1 2")


def _stored(app):
    root = app.config["DOCUMENT_STORAGE_PATH"]
    return [f for _, _, files in os.walk(root) for f in files] if os.path.isdir(root) else []


def _refused(response, field):
    # The id check's own message: SQLite tests cannot show PostgreSQL's 500, so the test pins
    # that the value was refused before any lookup, not by a later "not found" rule.
    assert response.status_code == 422, response.get_json()
    assert response.get_json()["errors"] == {field: ["Must be a valid id."]}


def test_malformed_category_ids_are_a_422_and_store_nothing(app, people):
    for bad in BAD_IDS:
        _refused(upload(people, "hr", "staff", bad), "categoryId")
    assert _stored(app) == []


def test_malformed_request_ids_are_a_422(app, people):
    contract = category_id(people, "Contract")
    for bad in BAD_IDS:
        _refused(upload(people, "staff", "staff", contract, requestId=bad), "requestId")
    assert _stored(app) == []


def test_malformed_replaces_ids_are_a_422(app, people):
    certificate = category_id(people, "Certificate")
    for bad in BAD_IDS:
        _refused(upload(people, "staff", "staff", certificate, replaces=bad), "replaces")
    assert _stored(app) == []


def test_blank_optional_ids_are_ignored_and_valid_ids_still_work(people):
    certificate = category_id(people, "Certificate")
    first = upload(people, "staff", "staff", certificate, requestId="", replaces="  ")
    assert first.status_code == 201
    second = upload(people, "staff", "staff", str(certificate),
                    replaces=str(first.get_json()["id"]))
    assert second.status_code == 201


def test_authorisation_is_still_decided_before_the_id_check(app, people):
    # Someone who may not reach the employee still gets a 404, not a hint about the form.
    for who in ("colleague", "ops_manager", "outsider"):
        assert upload(people, who, "staff", "abc").status_code == 404
    contract = category_id(people, "Contract")
    refused = upload(people, "staff", "staff", contract)  # HR-only category, valid id
    assert refused.status_code == 403
    assert _stored(app) == []


def test_ids_from_another_tenant_or_unknown_are_still_refused(people):
    staff_ref = people["employees"]["staff"]
    listed = call(people, "staff", "get", f"/employees/{staff_ref}/documents").get_json()
    assert listed == []
    assert upload(people, "hr", "staff", "2147483647").status_code == 422  # unknown category
    certificate = category_id(people, "Certificate")
    assert upload(people, "staff", "staff", certificate, replaces="2147483647").status_code == 404
