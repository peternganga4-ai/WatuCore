"""read_limited and LocalDocumentStorage.open: size rules, integrity and safe reads."""

import hashlib
import io
import os

import pytest

from app.core.errors import NotFoundError, StorageUnavailableError, ValidationError
from app.services.document_storage import LocalDocumentStorage, read_limited

DATA = b"%PDF-1.4 " + b"x" * 200_000  # several chunks


def _message(error):
    return error.value.to_dict()["errors"]["file"][0]


def test_read_limited_returns_a_rewound_copy_with_size_and_sha256():
    target, size, sha256 = read_limited(io.BytesIO(DATA), len(DATA))
    with target:
        assert target.read() == DATA
    assert size == len(DATA) and sha256 == hashlib.sha256(DATA).hexdigest()


def test_read_limited_rejects_oversized_and_empty_uploads():
    with pytest.raises(ValidationError) as error:
        read_limited(io.BytesIO(DATA), len(DATA) - 1)
    assert _message(error) == "The file is larger than allowed."
    with pytest.raises(ValidationError) as error:
        read_limited(io.BytesIO(b""), 10)
    assert _message(error) == "The file is empty."


def test_read_limited_writes_into_a_given_target_and_leaves_it_open():
    target = io.BytesIO()
    returned, size, _ = read_limited(io.BytesIO(b"abc"), 10, target)
    assert returned is target and not target.closed and target.getvalue() == b"abc"
    with pytest.raises(ValidationError):
        read_limited(io.BytesIO(b"abcd"), 3, target)
    assert not target.closed  # the caller owns (and closes) a target it passed in


def test_local_save_keeps_its_rules_and_leaves_nothing_on_failure(tmp_path):
    storage = LocalDocumentStorage(str(tmp_path))
    with pytest.raises(ValidationError):
        storage.save(io.BytesIO(DATA), len(DATA) - 1)
    with pytest.raises(ValidationError):
        storage.save(io.BytesIO(b""), 10)
    assert [f for _, _, files in os.walk(tmp_path) for f in files] == []
    stored = storage.save(io.BytesIO(DATA), len(DATA))
    assert stored.sha256 == hashlib.sha256(DATA).hexdigest() and stored.size == len(DATA)
    assert storage.stored_keys() == {stored.key}


def test_local_open_returns_a_readable_file_object(tmp_path):
    storage = LocalDocumentStorage(str(tmp_path))
    key = storage.save(io.BytesIO(DATA), len(DATA)).key
    with storage.open(key) as handle:
        assert handle.read() == DATA


def test_local_open_refuses_missing_and_foreign_keys(tmp_path):
    storage = LocalDocumentStorage(str(tmp_path))
    for key in ("ab/" + "ab" * 16, "../etc/passwd", "", None):
        with pytest.raises(NotFoundError):
            storage.open(key)


@pytest.mark.skipif(os.geteuid() == 0, reason="root can read any file")
def test_local_open_reports_an_unreadable_file_as_unavailable(tmp_path):
    storage = LocalDocumentStorage(str(tmp_path))
    key = storage.save(io.BytesIO(DATA), len(DATA)).key
    os.chmod(tmp_path / key, 0)
    try:
        with pytest.raises(StorageUnavailableError) as error:
            storage.open(key)
    finally:
        os.chmod(tmp_path / key, 0o600)
    body = error.value.to_dict()
    assert error.value.status_code == 503 and body["status"] == 503
    assert key not in str(body) and str(tmp_path) not in str(body)
