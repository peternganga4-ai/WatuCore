"""R2 downloads never copy more than the file category's upload limit to disk."""

import logging
import tempfile

import pytest

from app.core.errors import StorageUnavailableError
from app.extensions import db
from app.models import AuditLog
from app.services.document_storage import r2 as r2_module
from app.services.employee_service.photo import PHOTO_MAX_BYTES
from tests.r2_fakes import BUCKET, KEY, LIMIT, fake_s3, r2, r2_app  # noqa: F401
from tests.self_service_helpers import PNG, call, category_id, people, upload  # noqa: F401
from tests.test_profile_photo_and_email import _photo


class EndlessBody:
    """An object body that never ends; counts what was read and whether it was closed."""

    def __init__(self):
        self.read_bytes, self.closed = 0, False

    def read(self, size):
        self.read_bytes += size
        return b"x" * size

    def close(self):
        self.closed = True


def test_an_object_at_the_limit_downloads_whole(r2, fake_s3):
    fake_s3.objects[KEY] = b"y" * LIMIT
    assert r2.open(KEY).read() == b"y" * LIMIT


def test_an_oversized_object_is_unavailable_not_missing(r2, fake_s3, caplog):
    fake_s3.objects[KEY] = b"y" * (LIMIT + 1)
    with caplog.at_level(logging.WARNING), pytest.raises(StorageUnavailableError) as raised:
        r2.open(KEY)
    assert raised.value.message == StorageUnavailableError.default_message
    assert "head_bucket" not in [op for op, _ in fake_s3.calls]  # no missing-file path
    assert "larger than the download limit" in caplog.text
    assert KEY not in caplog.text and BUCKET not in caplog.text


def test_streaming_stops_once_the_limit_is_passed_and_discards_the_copy(r2, fake_s3,
                                                                        monkeypatch):
    body, spooled, real = EndlessBody(), [], tempfile.SpooledTemporaryFile
    monkeypatch.setattr(fake_s3, "get_object", lambda **_: {"Body": body})
    monkeypatch.setattr(r2_module.tempfile, "SpooledTemporaryFile",
                        lambda **kw: spooled.append(real(**kw)) or spooled[-1])
    with pytest.raises(StorageUnavailableError):
        r2.open(KEY)
    assert body.read_bytes == LIMIT + 1 and body.closed
    (target,) = spooled
    assert target.closed


def _actions(app) -> set:
    with app.app_context():
        return {action for (action,) in db.session.query(AuditLog.action)}


def test_an_oversized_document_is_a_503_without_a_missing_file_audit(r2_app, people,
                                                                    fake_s3):
    document_id = upload(people, "hr", "staff", category_id(people, "Contract")).get_json()["id"]
    (key,) = fake_s3.objects
    fake_s3.objects[key] += b"x" * r2_app.config["DOCUMENT_MAX_BYTES"]
    response = call(people, "staff", "get", f"/documents/{document_id}/download")
    assert response.status_code == 503
    assert response.get_json()["message"] == StorageUnavailableError.default_message
    assert not {"document.download_failed", "document.downloaded"} & _actions(r2_app)
    assert key not in response.get_data(as_text=True)


def test_photos_are_limited_to_the_photo_upload_size(r2_app, people, fake_s3):
    assert _photo(people, "staff", "staff").status_code == 200
    (key,) = fake_s3.objects
    path = f"/employees/{people['employees']['staff']}/photo"
    fake_s3.objects[key] = PNG + b"\x00" * (PHOTO_MAX_BYTES - len(PNG))
    assert call(people, "hr", "get", path).status_code == 200  # exactly at the limit
    fake_s3.objects[key] += b"\x00"
    assert call(people, "hr", "get", path).status_code == 503
