"""Documents and photos through the R2 adapter: same rules, honest failures."""

import logging

import pytest

from app.core.errors import StorageUnavailableError
from app.extensions import db
from app.models import AuditLog
from app.services.document_service import uploads
from tests.r2_fakes import BUCKET, ENDPOINT, fake_s3, r2_app, timeout  # noqa: F401
from tests.self_service_helpers import PDF, PNG, call, category_id, people, upload  # noqa: F401
from tests.test_profile_photo_and_email import _photo


def _fail(*_args, **_kwargs):
    raise RuntimeError("database write failed")


def _upload(people):
    return upload(people, "hr", "staff", category_id(people, "Contract"))


def _actions(app) -> set:
    with app.app_context():
        return {action for (action,) in db.session.query(AuditLog.action)}


def _download(people, who, document_id):
    return call(people, who, "get", f"/documents/{document_id}/download")


def test_upload_and_download_go_through_the_private_bucket(r2_app, people, fake_s3):
    document_id = _upload(people).get_json()["id"]
    (key,) = fake_s3.objects
    response = _download(people, "staff", document_id)
    assert response.status_code == 200 and response.data == PDF
    assert key not in response.get_data(as_text=True) and BUCKET not in str(response.headers)
    assert "document.downloaded" in _actions(r2_app)


def test_database_failure_after_upload_removes_the_object(r2_app, people, fake_s3, monkeypatch):
    monkeypatch.setattr(uploads, "audit", _fail)
    with pytest.raises(RuntimeError, match="database write failed"):
        _upload(people)
    assert fake_s3.objects == {} and "delete_object" in [op for op, _ in fake_s3.calls]


def test_failed_cleanup_keeps_the_original_error(r2_app, people, fake_s3, monkeypatch, caplog):
    monkeypatch.setattr(uploads, "audit", _fail)
    fake_s3.fail["delete_object"] = timeout()
    with caplog.at_level(logging.WARNING), \
            pytest.raises(RuntimeError, match="database write failed"):
        _upload(people)
    (orphan,) = fake_s3.objects
    assert "could not be removed (StorageUnavailableError)" in caplog.text
    assert orphan not in caplog.text and BUCKET not in caplog.text and ENDPOINT not in caplog.text


@pytest.mark.parametrize("operation", ["head_object", "get_object"])
def test_an_outage_is_a_503_and_never_a_missing_file(r2_app, people, fake_s3, operation):
    document_id = _upload(people).get_json()["id"]
    fake_s3.fail[operation] = timeout()
    response = _download(people, "staff", document_id)
    assert response.status_code == 503
    assert response.get_json()["message"] == StorageUnavailableError.default_message
    assert not {"document.download_failed", "document.downloaded"} & _actions(r2_app)
    body = response.get_data(as_text=True)
    assert BUCKET not in body and "cloudflarestorage" not in body


def test_a_genuinely_missing_object_is_reported_as_missing(r2_app, people, fake_s3):
    document_id = _upload(people).get_json()["id"]
    fake_s3.objects.clear()
    assert _download(people, "staff", document_id).status_code == 404
    assert "document.download_failed" in _actions(r2_app)


def test_authorisation_and_tenant_rules_apply_before_any_r2_request(r2_app, people, fake_s3):
    document_id = _upload(people).get_json()["id"]
    fake_s3.calls.clear()
    for who in ("colleague", "ops_manager", "outsider"):
        assert _download(people, who, document_id).status_code == 404
    assert fake_s3.calls == []


def test_profile_photos_use_the_same_bucket(r2_app, people, fake_s3):
    assert _photo(people, "staff", "staff").status_code == 200
    (first,) = fake_s3.objects
    path = f"/employees/{people['employees']['staff']}/photo"
    image = call(people, "hr", "get", path)
    assert image.status_code == 200 and image.data == PNG
    assert _photo(people, "staff", "staff").status_code == 200
    assert first not in fake_s3.objects and len(fake_s3.objects) == 1  # old photo deleted
    assert call(people, "outsider", "get", path).status_code == 404
    assert call(people, "staff", "delete", path).status_code == 200
    assert fake_s3.objects == {}
