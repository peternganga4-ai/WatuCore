"""Upload cleanup never hides the real error; storage faults are a safe 503."""

import io
import logging

import pytest

from app.core.errors import StorageUnavailableError
from app.extensions import db
from app.models import AuditLog, EmployeeDocument
from app.services.document_service import files, uploads
from app.services.document_storage import LocalDocumentStorage, private_file_response
from tests.self_service_helpers import call, category_id, people, upload  # noqa: F401


def _fail(*_args, **_kwargs):
    raise RuntimeError("database write failed")


def _broken_delete(_storage, _key):
    raise PermissionError("storage refused the delete")


def _upload(people):
    return upload(people, "hr", "staff", category_id(people, "Contract"))


def _stored(app):
    return LocalDocumentStorage(app.config["DOCUMENT_STORAGE_PATH"]).stored_keys()


def test_failed_upload_removes_its_file_and_raises_the_original_error(app, people,
                                                                      monkeypatch):
    monkeypatch.setattr(uploads, "audit", _fail)
    with pytest.raises(RuntimeError, match="database write failed"):
        _upload(people)
    assert _stored(app) == set()
    with app.app_context():
        assert db.session.query(EmployeeDocument).count() == 0


def test_failed_cleanup_never_replaces_the_original_error(app, people, monkeypatch, caplog):
    monkeypatch.setattr(uploads, "audit", _fail)
    monkeypatch.setattr(LocalDocumentStorage, "delete", _broken_delete)
    with caplog.at_level(logging.WARNING), \
            pytest.raises(RuntimeError, match="database write failed"):
        _upload(people)
    (orphan,) = _stored(app)  # left for check-document-storage to report
    assert "could not be removed (PermissionError)" in caplog.text
    assert orphan not in caplog.text and "storage refused" not in caplog.text


def test_unreadable_storage_is_a_safe_503_and_not_audited_as_a_download(app, people,
                                                                       monkeypatch):
    document_id = _upload(people).get_json()["id"]

    def unavailable(_storage, _key):
        raise StorageUnavailableError()

    monkeypatch.setattr(LocalDocumentStorage, "open", unavailable)
    response = call(people, "staff", "get", f"/documents/{document_id}/download")
    assert response.status_code == 503
    assert response.get_json()["message"] == StorageUnavailableError.default_message
    with app.app_context():
        actions = {a for (a,) in db.session.query(AuditLog.action)}
    assert "document.downloaded" not in actions and "document.download_failed" not in actions


def test_download_closes_the_file_when_the_audit_cannot_be_saved(app, people, monkeypatch):
    document_id = _upload(people).get_json()["id"]
    opened, real_open = [], LocalDocumentStorage.open
    monkeypatch.setattr(LocalDocumentStorage, "open",
                        lambda storage, key: opened.append(real_open(storage, key)) or opened[-1])
    monkeypatch.setattr(files, "audit", _fail)
    with pytest.raises(RuntimeError, match="database write failed"):
        call(people, "staff", "get", f"/documents/{document_id}/download")
    assert len(opened) == 1 and opened[0].closed


def test_closing_the_response_closes_the_file(app):
    handle = io.BytesIO(b"%PDF-1.4 body")
    with app.test_request_context():
        response = private_file_response(handle, "application/pdf", "a.pdf")
        assert response.content_length == 13
        assert response.headers["Content-Disposition"].startswith("attachment")
        assert response.headers["Cache-Control"] == "private, no-store"
        assert response.headers["X-Content-Type-Options"] == "nosniff"
        response.close()  # what the WSGI server does after sending the body
    assert handle.closed


def test_check_command_reports_unavailable_storage_with_exit_2(app, people, monkeypatch):
    monkeypatch.setattr(LocalDocumentStorage, "stored_keys",
                        lambda _storage: (_ for _ in ()).throw(StorageUnavailableError()))
    result = app.test_cli_runner().invoke(args=["check-document-storage"])
    assert result.exit_code == 2
    assert "StorageUnavailableError" in result.output
    assert app.config["DOCUMENT_STORAGE_PATH"] not in result.output
