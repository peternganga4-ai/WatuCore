"""`flask check-document-storage` is read-only; a missing file is a clear, audited 404."""

import os

from app.extensions import db
from app.models import AuditLog, EmployeeDocument
from tests.self_service_helpers import call, category_id, people, upload  # noqa: F401

ORPHAN = "ab/" + "ab" * 16


def _check(app):
    return app.test_cli_runner().invoke(args=["check-document-storage"])


def _document(app, people, name="Jane-contract-secret.pdf"):
    response = upload(people, "hr", "staff", category_id(people, "Contract"), name=name)
    assert response.status_code == 201
    document_id = response.get_json()["id"]
    with app.app_context():
        key = db.session.get(EmployeeDocument, document_id).storage_key
    return document_id, os.path.join(app.config["DOCUMENT_STORAGE_PATH"], key)


def _counts(app):
    with app.app_context():
        return db.session.query(EmployeeDocument).count(), db.session.query(AuditLog).count()


def test_empty_or_absent_storage_is_consistent(app, people):
    result = _check(app)
    assert result.exit_code == 0, result.output
    assert "Document records: 0" in result.output
    os.makedirs(app.config["DOCUMENT_STORAGE_PATH"], exist_ok=True)
    assert _check(app).exit_code == 0


def test_consistent_storage_reports_no_problems(app, people):
    _document(app, people)
    result = _check(app)
    assert result.exit_code == 0, result.output
    assert "Records with their stored file: 1" in result.output


def test_missing_file_is_reported_by_id_only(app, people):
    document_id, path = _document(app, people)
    os.remove(path)
    before = _counts(app)
    result = _check(app)
    assert result.exit_code == 1
    assert f"Document ids: {document_id}" in result.output
    for private in ("Jane", "secret", "contract", ".pdf", app.config["DOCUMENT_STORAGE_PATH"]):
        assert private not in result.output
    assert _counts(app) == before


def test_orphan_file_is_reported_and_left_in_place(app, people):
    _document(app, people)
    orphan = os.path.join(app.config["DOCUMENT_STORAGE_PATH"], ORPHAN)
    os.makedirs(os.path.dirname(orphan), exist_ok=True)
    with open(orphan, "wb") as handle:
        handle.write(b"%PDF-1.4 stray\n")
    result = _check(app)
    assert result.exit_code == 1
    assert f"Storage key: {ORPHAN}" in result.output and os.path.isfile(orphan)


def test_unreadable_storage_is_reported_clearly(app, people, tmp_path):
    not_a_folder = tmp_path / "not-a-folder"
    not_a_folder.write_bytes(b"x")
    app.config["DOCUMENT_STORAGE_PATH"] = str(not_a_folder)
    result = _check(app)
    assert result.exit_code == 2
    assert "Document storage could not be read" in result.output


def test_missing_file_download_is_a_clear_audited_404(app, people):
    document_id, path = _document(app, people)
    os.remove(path)
    response = call(people, "staff", "get", f"/documents/{document_id}/download")
    assert response.status_code == 404
    body = response.get_data(as_text=True)
    assert "missing from storage" in body and "secret" not in body
    assert path not in body and os.path.basename(path) not in body  # no path or storage key
    with app.app_context():
        row = db.session.query(AuditLog).filter_by(action="document.download_failed").one()
        assert (row.status, row.resource_id) == ("failure", str(document_id))
    for who in ("colleague", "outsider"):  # access rules are still checked first
        assert call(people, who, "get", f"/documents/{document_id}/download").status_code == 404
    with app.app_context():
        assert db.session.query(AuditLog).filter_by(action="document.download_failed").count() == 1
