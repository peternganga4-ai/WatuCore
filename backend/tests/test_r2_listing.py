"""R2 listing: paginated, keys only, and only keys in the storage-key format."""

import io

import pytest

from app.core.errors import StorageUnavailableError
from tests.r2_fakes import client_error, fake_s3, r2, timeout  # noqa: F401


def test_listing_follows_every_page(r2, fake_s3):
    saved = {r2.save(io.BytesIO(b"file %d" % n), 64).key for n in range(5)}
    fake_s3.calls.clear()
    assert r2.stored_keys() == saved
    assert [op for op, _ in fake_s3.calls] == ["list_objects_v2"]


def test_listing_returns_only_storage_keys(r2, fake_s3):
    key = r2.save(io.BytesIO(b"real"), 64).key
    for other in ("notes.txt", "ab/short", "AB/" + "a" * 32, "ab/" + "a" * 32 + "/x"):
        fake_s3.objects[other] = b"stray"
    assert r2.stored_keys() == {key}


def test_an_empty_bucket_lists_nothing(r2):
    assert r2.stored_keys() == set()


@pytest.mark.parametrize("error", [timeout(), client_error("AccessDenied", 403),
                                   client_error("NoSuchBucket", 404),
                                   client_error("404", 404)])
def test_listing_failures_are_unavailable(r2, fake_s3, error):
    fake_s3.fail["list_objects_v2"] = error
    with pytest.raises(StorageUnavailableError):
        r2.stored_keys()
