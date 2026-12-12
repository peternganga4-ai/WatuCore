"""Running one R2 request and classifying how it failed.

Only a genuine "no such object" answer becomes `ObjectAbsent`. Everything else
(refused credentials, timeouts, connection failures, server errors, anything
unexpected) becomes a 503 StorageUnavailableError, so an outage is never
reported as a missing document. The original error can name the endpoint,
bucket or key, so it is neither chained nor logged: the log gets its type and
S3 error code only.
"""

import logging

from botocore.exceptions import ClientError

from app.core.errors import ApiError, StorageUnavailableError
from .limits import CHUNK

MISSING_CODES = frozenset({"404", "NoSuchKey", "NotFound"})
log = logging.getLogger(__name__)


class ObjectAbsent(Exception):
    """R2 answered that the object does not exist."""


def _code(error) -> str:
    if isinstance(error, ClientError):
        return str(error.response.get("Error", {}).get("Code") or "")
    return ""


def r2_call(operation, *args, **kwargs):
    try:
        return operation(*args, **kwargs)
    except ApiError:
        raise
    except Exception as error:  # noqa: BLE001 - every other failure is "unavailable"
        code = _code(error)
        if code in MISSING_CODES:
            raise ObjectAbsent() from None
        log.warning("Document storage request failed (%s%s).", type(error).__name__,
                    f" {code}" if code else "")
        raise StorageUnavailableError() from None


def copy_body(body, target, max_bytes: int) -> None:
    """Stream a downloaded object into `target`, reading at most `max_bytes` + 1 bytes.

    A larger object is never truncated: it is refused as soon as it passes the limit
    (a 503, not a missing file), so it cannot fill the disk behind the spooled file.
    """
    size = 0
    while chunk := body.read(min(CHUNK, max_bytes + 1 - size)):
        size += len(chunk)
        if size > max_bytes:
            log.warning("Document storage object is larger than the download limit.")
            raise StorageUnavailableError()
        target.write(chunk)
