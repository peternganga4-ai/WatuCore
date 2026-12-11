"""Local-disk storage under one private root directory."""

import os
import re
import secrets
import tempfile
from dataclasses import dataclass

from app.core.errors import NotFoundError, StorageUnavailableError
from .limits import read_limited

# Keys are generated here only, so a key can never reach outside the root.
KEY_PATTERN = re.compile(r"^[0-9a-f]{2}/[0-9a-f]{32}$")


@dataclass(frozen=True)
class StoredFile:
    key: str
    size: int
    sha256: str


class LocalDocumentStorage:
    def __init__(self, root: str):
        self.root = os.path.abspath(root)

    def _path(self, key: str) -> str:
        if not KEY_PATTERN.match(key or ""):
            raise NotFoundError("The file could not be found.")
        return os.path.join(self.root, key)

    def save(self, stream, max_bytes: int) -> StoredFile:
        """Copy the upload to a new random key; nothing is kept if it is too large."""
        token = secrets.token_hex(16)
        key = f"{token[:2]}/{token}"
        folder = os.path.dirname(self._path(key))
        os.makedirs(folder, mode=0o700, exist_ok=True)
        # Written to a temp file and renamed at the end, so a partial upload never appears
        # under a real key.
        handle, temp_path = tempfile.mkstemp(dir=folder, prefix=".upload-")
        try:
            with os.fdopen(handle, "wb") as target:
                _, size, sha256 = read_limited(stream, max_bytes, target)
            # Readable by the app user only: files are served through the API, never directly.
            os.chmod(temp_path, 0o600)
            os.replace(temp_path, self._path(key))
        except BaseException:
            if os.path.exists(temp_path):
                os.remove(temp_path)
            raise
        return StoredFile(key=key, size=size, sha256=sha256)

    def exists(self, key: str) -> bool:
        try:
            return os.path.isfile(self._path(key))
        except NotFoundError:  # not a key this storage could have made
            return False

    def stored_keys(self) -> set[str]:
        """Every complete stored file's key; read-only. An absent root holds nothing yet.
        OSError (unreadable root or folder) is left to the caller to report."""
        if not os.path.exists(self.root):
            return set()
        keys = set()
        for folder in os.listdir(self.root):
            folder_path = os.path.join(self.root, folder)
            if os.path.isdir(folder_path):
                keys.update(f"{folder}/{name}" for name in os.listdir(folder_path)
                            if KEY_PATTERN.match(f"{folder}/{name}"))
        return keys

    def open(self, key: str):
        """The stored file, opened read-only; the caller (or its response) closes it."""
        path = self._path(key)
        if not os.path.isfile(path):
            raise NotFoundError("The file could not be found.")
        try:
            return open(path, "rb")
        except FileNotFoundError:  # removed between the check and the open
            raise NotFoundError("The file could not be found.") from None
        except OSError:  # e.g. unreadable: a server-side fault, not a missing file
            raise StorageUnavailableError() from None

    def delete(self, key: str) -> None:
        path = self._path(key)
        if os.path.isfile(path):
            os.remove(path)
