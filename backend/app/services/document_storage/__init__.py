"""Private file storage for employee documents and profile photos.

DOCUMENT_STORAGE_BACKEND picks the adapter: "local" (default; production points
DOCUMENT_STORAGE_PATH at a private, persistent, backed-up volume) or "r2" (a
private Cloudflare R2 bucket). Every adapter offers save, exists, open (a
readable file object, never a path or URL), delete and stored_keys.
"""

import os

from flask import current_app

from app.config.storage_settings import r2_settings, require_valid_storage, storage_backend
from .keys import StoredFile  # noqa: F401
from .limits import read_limited  # noqa: F401
from .local import LocalDocumentStorage  # noqa: F401
from .serving import discard_file, private_file_response  # noqa: F401
from .validation import ALLOWED_TYPES, IMAGE_TYPES, check_upload, safe_filename  # noqa: F401


def get_storage(max_download_bytes: int | None = None):
    """The configured adapter. Invalid settings raise; R2 never falls back to local.

    `max_download_bytes` caps what R2 `open` copies (default: DOCUMENT_MAX_BYTES, the
    document upload limit); local files are read in place, so it does not apply.
    """
    config = current_app.config
    require_valid_storage(config)
    if storage_backend(config) == "r2":
        # Imported here, so local development never loads boto3 or botocore.
        from .r2 import R2DocumentStorage
        from .r2_client import r2_client
        settings = r2_settings(config)
        limit = max_download_bytes or config["DOCUMENT_MAX_BYTES"]
        return R2DocumentStorage(r2_client(settings), settings.bucket, limit)
    root = config.get("DOCUMENT_STORAGE_PATH")
    # Development default: backend/instance/documents (git-ignored, never served).
    root = root or os.path.join(current_app.instance_path, "documents")
    return LocalDocumentStorage(root)
