"""R2 reads, existence and deletion: a missing object is never confused with an outage."""

import pytest

from app.core.errors import NotFoundError, StorageUnavailableError
from tests.r2_fakes import KEY, client_error, fake_s3, offline, r2, timeout  # noqa: F401

OUTAGES = [timeout, offline, lambda: client_error("InternalError", 500),
           lambda: client_error("AccessDenied", 403), lambda: client_error("SlowDown", 503),
           lambda: RuntimeError("unexpected")]


def test_open_returns_a_closable_file_with_the_contents(r2, fake_s3):
    fake_s3.objects[KEY] = b"stored bytes"
    handle = r2.open(KEY)
    assert handle.read() == b"stored bytes"
    handle.close()
    assert handle.closed


def test_open_of_a_missing_object_is_not_found(r2, fake_s3):
    with pytest.raises(NotFoundError):
        r2.open(KEY)
    assert [op for op, _ in fake_s3.calls] == ["get_object", "head_bucket"]


@pytest.mark.parametrize("make_error", OUTAGES)
def test_open_during_an_outage_is_unavailable_not_missing(r2, fake_s3, make_error):
    fake_s3.objects[KEY] = b"stored bytes"
    fake_s3.fail["get_object"] = make_error()
    with pytest.raises(StorageUnavailableError):
        r2.open(KEY)


def test_a_failure_while_streaming_is_unavailable(r2, fake_s3, monkeypatch):
    fake_s3.objects[KEY] = b"stored bytes"
    body_closed = []

    class BrokenBody:
        def read(self, _size):
            raise timeout()

        def close(self):
            body_closed.append(True)

    monkeypatch.setattr(fake_s3, "get_object", lambda **_: {"Body": BrokenBody()})
    with pytest.raises(StorageUnavailableError):
        r2.open(KEY)
    assert body_closed == [True]


def test_exists_is_false_only_for_a_genuinely_missing_object(r2, fake_s3):
    assert r2.exists(KEY) is False
    fake_s3.objects[KEY] = b"x"
    assert r2.exists(KEY) is True


@pytest.mark.parametrize("make_error", OUTAGES)
def test_exists_during_an_outage_raises(r2, fake_s3, make_error):
    fake_s3.fail["head_object"] = make_error()
    with pytest.raises(StorageUnavailableError):
        r2.exists(KEY)


def test_a_404_from_a_missing_bucket_is_an_outage(r2, fake_s3):
    fake_s3.fail["head_bucket"] = client_error("404", 404, "HeadBucket")
    with pytest.raises(StorageUnavailableError):
        r2.exists(KEY)
    with pytest.raises(StorageUnavailableError):
        r2.open(KEY)


def test_deleting_an_absent_object_is_safe(r2, fake_s3):
    r2.delete(KEY)
    fake_s3.fail["delete_object"] = client_error("NoSuchKey", 404)
    r2.delete(KEY)


@pytest.mark.parametrize("make_error", OUTAGES)
def test_unexpected_delete_failures_raise(r2, fake_s3, make_error):
    fake_s3.objects[KEY] = b"x"
    fake_s3.fail["delete_object"] = make_error()
    with pytest.raises(StorageUnavailableError):
        r2.delete(KEY)
    assert KEY in fake_s3.objects
