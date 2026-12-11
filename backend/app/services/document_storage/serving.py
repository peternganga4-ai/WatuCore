"""Serving a stored file to an already-authorised caller, and discarding unused files."""

import os

from flask import current_app, send_file


def private_file_response(handle, mimetype: str, download_name: str | None = None):
    """Stream an open file with private, no-store headers. The response closes it.

    `download_name` makes it an attachment (documents); photos are shown inline.
    """
    size = handle.seek(0, os.SEEK_END)
    handle.seek(0)
    response = send_file(handle, mimetype=mimetype, as_attachment=download_name is not None,
                         download_name=download_name, max_age=0, conditional=False,
                         etag=False)
    response.content_length = size
    # Personal data: browsers and proxies must not cache it or guess its type.
    response.headers["Cache-Control"] = "private, no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response


def discard_file(storage, key: str) -> None:
    """Delete a file nothing needs any more, without ever raising.

    Used when cleaning up after a failed change (the original error must stay the
    one reported) and after a committed replacement (the change already succeeded).
    A file left behind is listed as an orphan by `flask check-document-storage`.
    """
    try:
        storage.delete(key)
    except Exception as error:  # noqa: BLE001 - cleanup must never mask the real outcome
        # The error type only: no key, path or filename reaches the logs.
        current_app.logger.warning("A stored file could not be removed (%s); "
                                   "check-document-storage will list it.",
                                   type(error).__name__)
