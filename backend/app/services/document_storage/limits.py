"""Reading an upload within a size limit, hashing it on the way.

Shared by every storage adapter so the size, empty-file and integrity rules are
written once. The limit is enforced while streaming: an oversized upload is
never read in full.
"""

import hashlib
import tempfile

from app.core.errors import ValidationError

CHUNK = 64 * 1024
# Small uploads stay in memory; larger ones spill to an unnamed temporary file.
SPOOL_BYTES = 1024 * 1024


def read_limited(stream, max_bytes: int, target=None) -> tuple:
    """Copy `stream` into `target` (default: a new spooled temporary file).

    Returns (target, size, sha256 hex), with a new target rewound to the start.
    Raises a 422 when the upload is empty or larger than `max_bytes`; a target
    created here is then closed, so nothing of the upload is kept.
    """
    owned = target is None
    if owned:
        target = tempfile.SpooledTemporaryFile(max_size=SPOOL_BYTES)
    digest, size = hashlib.sha256(), 0
    try:
        while chunk := stream.read(CHUNK):
            size += len(chunk)
            if size > max_bytes:
                raise ValidationError({"file": ["The file is larger than allowed."]})
            digest.update(chunk)
            target.write(chunk)
        if size == 0:
            raise ValidationError({"file": ["The file is empty."]})
    except BaseException:
        if owned:
            target.close()
        raise
    if owned:
        target.seek(0)
    return target, size, digest.hexdigest()
