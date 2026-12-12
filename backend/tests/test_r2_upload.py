"""R2 uploads: settled locally first, then one private, metadata-free PUT."""

import base64
import hashlib
import io

import pytest

from app.core.errors import NotFoundError, StorageUnavailableError, ValidationError
from app.services.document_storage.keys import KEY_PATTERN
from tests.r2_fakes import BUCKET, client_error, fake_s3, offline, r2  # noqa: F401

CONTENT = b"%PDF-1.4 contract of Jane Example\n"


def test_upload_sends_the_generated_key_size_and_checksum(r2, fake_s3):
    stored = r2.save(io.BytesIO(CONTENT), 1024)
    ((operation, params),) = fake_s3.calls
    assert operation == "put_object"
    assert params["Bucket"] == BUCKET and params["Key"] == stored.key
    assert KEY_PATTERN.match(stored.key)
    assert params["ContentLength"] == len(CONTENT) == stored.size
    digest = hashlib.sha256(CONTENT).digest()
    assert params["ChecksumSHA256"] == base64.b64encode(digest).decode()
    assert stored.sha256 == digest.hex()
    assert fake_s3.objects[stored.key] == CONTENT


def test_upload_carries_no_personal_metadata(r2, fake_s3):
    r2.save(io.BytesIO(CONTENT), 1024)
    ((_, params),) = fake_s3.calls
    assert set(params) == {"Bucket", "Key", "Body", "ContentLength", "ContentType",
                           "ChecksumSHA256"}
    assert params["ContentType"] == "application/octet-stream"
    assert "Jane" not in repr({k: v for k, v in params.items() if k != "Body"})


def test_upload_keys_are_random(r2):
    assert r2.save(io.BytesIO(CONTENT), 1024).key != r2.save(io.BytesIO(CONTENT), 1024).key


@pytest.mark.parametrize("content", [b"", b"x" * 1025])
def test_empty_or_oversized_files_never_reach_r2(r2, fake_s3, content):
    with pytest.raises(ValidationError):
        r2.save(io.BytesIO(content), 1024)
    assert fake_s3.calls == []


@pytest.mark.parametrize("key", ["", None, "../etc/passwd", "AB/" + "a" * 32,
                                 "ab/" + "a" * 31, "ab/" + "a" * 32 + "/x", "https://x/y"])
def test_invalid_keys_never_reach_r2(r2, fake_s3, key):
    with pytest.raises(NotFoundError):
        r2.open(key)
    with pytest.raises(NotFoundError):
        r2.delete(key)
    assert r2.exists(key) is False
    assert fake_s3.calls == []


@pytest.mark.parametrize("error", [offline(), client_error("AccessDenied", 403),
                                   client_error("InternalError", 500),
                                   client_error("NoSuchBucket", 404)])
def test_failed_upload_is_unavailable_and_reveals_nothing(r2, fake_s3, error):
    fake_s3.fail["put_object"] = error
    with pytest.raises(StorageUnavailableError) as raised:
        r2.save(io.BytesIO(CONTENT), 1024)
    assert raised.value.__cause__ is None and raised.value.__suppress_context__
    assert BUCKET not in str(raised.value) and "r2.cloudflarestorage" not in str(raised.value)
