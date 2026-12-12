"""Cloudflare R2 storage through its S3-compatible API, in a private bucket.

Files are only ever reached through this adapter behind the authenticated API
routes: no public bucket, r2.dev address, custom domain or presigned URL, and no
URL, bucket or key is returned to a caller. Objects use the same random keys as
local storage, a neutral content type, and no metadata, so the bucket holds no
names, filenames, companies or categories.
"""

import base64
import tempfile

from app.core.errors import NotFoundError, StorageUnavailableError
from .keys import KEY_PATTERN, StoredFile, checked_key, new_key
from .limits import SPOOL_BYTES, read_limited
from .r2_calls import ObjectAbsent, copy_body, r2_call

OBJECT_TYPE = "application/octet-stream"

class R2DocumentStorage:
    def __init__(self, client, bucket: str, max_bytes: int):
        # Largest object `open` will copy: the upload limit of the file's category.
        self._client, self._bucket, self._max_bytes = client, bucket, max_bytes

    def __repr__(self) -> str:  # never shows the bucket
        return "R2DocumentStorage()"

    def _confirm_bucket(self) -> None:
        """A 404 can also mean the bucket itself is missing: that is an outage."""
        try:
            r2_call(self._client.head_bucket, Bucket=self._bucket)
        except ObjectAbsent:
            raise StorageUnavailableError() from None

    def save(self, stream, max_bytes: int) -> StoredFile:
        """Size, emptiness and SHA-256 are settled locally, before any request."""
        body, size, sha256 = read_limited(stream, max_bytes)
        key = new_key()
        try:
            r2_call(self._client.put_object, Bucket=self._bucket, Key=key, Body=body,
                    ContentLength=size, ContentType=OBJECT_TYPE,
                    ChecksumSHA256=base64.b64encode(bytes.fromhex(sha256)).decode())
        except ObjectAbsent:  # a 404 on upload: the bucket is missing
            raise StorageUnavailableError() from None
        finally:
            body.close()
        return StoredFile(key=key, size=size, sha256=sha256)

    def exists(self, key: str) -> bool:
        if not KEY_PATTERN.match(key or ""):
            return False  # not a key this storage could have made
        try:
            r2_call(self._client.head_object, Bucket=self._bucket, Key=key)
        except ObjectAbsent:
            self._confirm_bucket()
            return False
        return True

    def open(self, key: str):
        """The object, copied into a spooled temporary file (in memory up to SPOOL_BYTES,
        then on disk, never past the size limit) and rewound; the caller closes it."""
        key = checked_key(key)
        try:
            response = r2_call(self._client.get_object, Bucket=self._bucket, Key=key)
        except ObjectAbsent:
            self._confirm_bucket()
            raise NotFoundError("The file could not be found.") from None
        target = tempfile.SpooledTemporaryFile(max_size=SPOOL_BYTES)
        try:
            r2_call(copy_body, response["Body"], target, self._max_bytes)
        except BaseException:
            target.close()
            raise
        finally:
            response["Body"].close()
        target.seek(0)
        return target

    def stored_keys(self) -> set[str]:
        """Every object key in the storage-key format; no contents or metadata are read."""
        def collect() -> set[str]:
            pages = self._client.get_paginator("list_objects_v2").paginate(Bucket=self._bucket)
            return {item["Key"] for page in pages for item in page.get("Contents", ())
                    if KEY_PATTERN.match(item.get("Key") or "")}
        try:
            return r2_call(collect)
        except ObjectAbsent:
            raise StorageUnavailableError() from None

    def delete(self, key: str) -> None:
        """Deleting an object that is already gone is not an error."""
        key = checked_key(key)
        try:
            r2_call(self._client.delete_object, Bucket=self._bucket, Key=key)
        except ObjectAbsent:
            pass
