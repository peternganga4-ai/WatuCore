"""Document storage settings a server must get right before it starts.

Every environment refuses an unknown backend or an incomplete or invalid R2
configuration. Production local storage also needs an explicit absolute path
on durable storage (not a temporary directory).
"""

import posixpath

from app.config.storage_settings import storage_backend, storage_setting_problems

TEMPORARY_ROOTS = ("/tmp", "/var/tmp", "/dev/shm")


def _durable_path(path: str) -> bool:
    if not path.startswith("/"):
        return False
    path = posixpath.normpath(path)
    return not any(path == root or path.startswith(root + "/") for root in TEMPORARY_ROOTS)


def storage_problems(config) -> list[str]:
    """Production rules: valid backend settings, and a durable path for local storage."""
    problems = storage_setting_problems(config)
    if problems or storage_backend(config) != "local":
        return problems
    if not _durable_path(config.get("DOCUMENT_STORAGE_PATH") or ""):
        return ["Set DOCUMENT_STORAGE_PATH to an absolute, private, backed-up directory; "
                "employee documents are stored there."]
    return []


def check_storage_settings(config) -> None:
    """Development and test servers: refuse invalid backend settings, without fallback."""
    problems = storage_setting_problems(config)
    if problems:
        raise RuntimeError("Refusing to start with unsafe settings: " + " ".join(problems))
