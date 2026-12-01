"""Uploads: who may upload what, file validation, and no orphan files."""

import os

from tests.self_service_helpers import (PDF, PNG, call, category_id, notified,  # noqa: F401
                                        people, upload)


def _stored_files(app):
    root = app.config["DOCUMENT_STORAGE_PATH"]
    return [f for _, _, files in os.walk(root) for f in files] if os.path.isdir(root) else []


def test_employee_uploads_to_an_uploadable_category_and_hr_is_told(app, people):
    response = upload(people, "staff", "staff", category_id(people, "Certificate"))
    assert response.status_code == 201
    assert response.get_json()["status"] == "Uploaded"
    assert "Document awaiting review" in notified(app, people, "hr")
    assert len(_stored_files(app)) == 1


def test_employee_cannot_upload_hr_only_categories_or_to_others(app, people):
    contract = category_id(people, "Contract")
    assert upload(people, "staff", "staff", contract).status_code == 403
    certificate = category_id(people, "Certificate")
    assert upload(people, "staff", "colleague", certificate).status_code == 404
    assert _stored_files(app) == []


def test_disallowed_or_disguised_files_are_refused_and_not_stored(app, people):
    certificate = category_id(people, "Certificate")
    assert upload(people, "staff", "staff", certificate, name="run.exe").status_code == 422
    disguised = upload(people, "staff", "staff", certificate, content=b"MZ fake", name="cv.pdf")
    assert disguised.status_code == 422
    assert upload(people, "staff", "staff", certificate, content=PNG,
                  name="scan.pdf").status_code == 422
    assert _stored_files(app) == []


def test_oversized_file_is_refused_and_not_stored(app, people):
    app.config["DOCUMENT_MAX_BYTES"] = 64
    big = PDF + b"x" * 200
    response = upload(people, "staff", "staff", category_id(people, "Certificate"), content=big)
    assert response.status_code == 422 and _stored_files(app) == []


def test_hr_upload_is_approved_and_needs_no_second_review(people):
    response = upload(people, "hr", "staff", category_id(people, "Contract"))
    assert response.status_code == 201 and response.get_json()["status"] == "Approved"


def test_employee_can_replace_own_pending_but_not_approved_files(people):
    certificate = category_id(people, "Certificate")
    first = upload(people, "staff", "staff", certificate).get_json()["id"]
    second = upload(people, "staff", "staff", certificate, replaces=str(first))
    assert second.status_code == 201
    listed = call(people, "staff", "get", f"/employees/{people['employees']['staff']}/documents")
    assert [row["id"] for row in listed.get_json()] == [second.get_json()["id"]]
    approved = upload(people, "hr", "staff", category_id(people, "Contract")).get_json()["id"]
    refused = upload(people, "staff", "staff", certificate, replaces=str(approved))
    assert refused.status_code == 403


def test_a_failed_record_leaves_no_file_behind(app, people, monkeypatch):
    from app.services.document_service import uploads

    def broken(*_args, **_kwargs):
        raise RuntimeError("database unavailable")

    monkeypatch.setattr(uploads, "audit", broken)
    app.config["PROPAGATE_EXCEPTIONS"] = False
    response = upload(people, "staff", "staff", category_id(people, "Certificate"))
    assert response.status_code == 500 and _stored_files(app) == []
