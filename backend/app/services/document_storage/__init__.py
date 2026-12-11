"""Private file storage for employee documents and profile photos.

Only the local adapter exists. Production points DOCUMENT_STORAGE_PATH at a
private, persistent, backed-up volume. An adapter offers save, exists, open (a
readable file object, never a path), delete and stored_keys, so an object store
can implement the same interface.
"""

import os

from flask import current_app

from .limits import read_limited  # noqa: F401
from .local import LocalDocumentStorage, StoredFile  # noqa: F401
from .serving import discard_file, private_file_response  # noqa: F401
from .validation import ALLOWED_TYPES, IMAGE_TYPES, check_upload, safe_filename  # noqa: F401


def get_storage() -> LocalDocumentStorage:
    root = current_app.config.get("DOCUMENT_STORAGE_PATH")
    # Development default: backend/instance/documents (git-ignored, never served).
    root = root or os.path.join(current_app.instance_path, "documents")
    return LocalDocumentStorage(root)
