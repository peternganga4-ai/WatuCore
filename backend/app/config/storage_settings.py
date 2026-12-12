"""Which document storage backend to use, and whether its settings are complete.

Pure functions over the Flask config. Messages name settings but never echo a
value, so no endpoint, bucket or credential reaches an error or a log. There is
no fallback: R2 selected but misconfigured is an error, never local storage.
"""

import re
from dataclasses import dataclass, field

BACKENDS = ("local", "r2")
R2_SETTINGS = ("R2_ENDPOINT_URL", "R2_BUCKET", "R2_ACCESS_KEY_ID", "R2_SECRET_ACCESS_KEY")
# The S3 API endpoint of one Cloudflare account; ".eu." for the EU jurisdiction.
R2_ENDPOINT = re.compile(r"^https://[0-9a-f]{32}(\.eu)?\.r2\.cloudflarestorage\.com/?$")
R2_BUCKET = re.compile(r"^[a-z0-9][a-z0-9-]{1,61}[a-z0-9]$")


@dataclass(frozen=True)
class R2Settings:
    endpoint_url: str
    bucket: str = field(repr=False)
    access_key_id: str = field(repr=False)
    secret_access_key: str = field(repr=False)


def _value(config, name: str) -> str:
    return (config.get(name) or "").strip()


def storage_backend(config) -> str:
    """The configured backend; local when the setting is absent."""
    return _value(config, "DOCUMENT_STORAGE_BACKEND").lower() or "local"


def storage_setting_problems(config) -> list[str]:
    backend = storage_backend(config)
    if backend not in BACKENDS:
        return ["DOCUMENT_STORAGE_BACKEND must be 'local' or 'r2'."]
    if backend != "r2":
        return []
    missing = [name for name in R2_SETTINGS if not _value(config, name)]
    if missing:
        return [f"DOCUMENT_STORAGE_BACKEND=r2 also needs {', '.join(missing)}."]
    problems = []
    if not R2_ENDPOINT.match(_value(config, "R2_ENDPOINT_URL")):
        problems.append("R2_ENDPOINT_URL must be https://<account id>.r2.cloudflarestorage.com "
                        "(or https://<account id>.eu.r2.cloudflarestorage.com).")
    if not R2_BUCKET.match(_value(config, "R2_BUCKET")):
        problems.append("R2_BUCKET must be a valid bucket name (3-63 lowercase letters, "
                        "digits or hyphens).")
    return problems


def require_valid_storage(config) -> None:
    problems = storage_setting_problems(config)
    if problems:
        raise RuntimeError("Invalid document storage settings: " + " ".join(problems))


def r2_settings(config) -> R2Settings:
    require_valid_storage(config)
    if storage_backend(config) != "r2":
        raise RuntimeError("Invalid document storage settings: R2 is not selected.")
    return R2Settings(_value(config, "R2_ENDPOINT_URL").rstrip("/"), _value(config, "R2_BUCKET"),
                      _value(config, "R2_ACCESS_KEY_ID"), _value(config, "R2_SECRET_ACCESS_KEY"))
