"""Upload checks: extension, matching file signature, and a safe display name.

The content type stored and served is decided here from the extension and the
file's first bytes, never taken from the browser's claim.
"""

import os
import re
import unicodedata

from app.core.errors import ValidationError

# extension -> (content type, leading signature bytes)
ALLOWED_TYPES = {
    "pdf": ("application/pdf", b"%PDF-"),
    "png": ("image/png", b"\x89PNG\r\n\x1a\n"),
    "jpg": ("image/jpeg", b"\xff\xd8\xff"),
    "jpeg": ("image/jpeg", b"\xff\xd8\xff"),
    "docx": ("application/vnd.openxmlformats-officedocument.wordprocessingml.document",
             b"PK\x03\x04"),
}
IMAGE_TYPES = {"png", "jpg", "jpeg"}


def safe_filename(name: str | None) -> str:
    """A display name with no path, control characters or quotes; never a storage path."""
    base = os.path.basename((name or "").replace("\\", "/"))
    base = "".join(ch for ch in unicodedata.normalize("NFC", base)
                   if unicodedata.category(ch)[0] != "C")
    base = re.sub(r'["<>|*?:]', "_", base).strip(" .")
    return (base or "document")[:200]


def check_upload(upload, allowed=None) -> tuple[str, str]:
    """Return (display filename, content type) or raise a 422 for a disallowed file."""
    if upload is None or not upload.filename:
        raise ValidationError({"file": ["Choose a file to upload."]})
    filename = safe_filename(upload.filename)
    extension = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    allowed = allowed or set(ALLOWED_TYPES)
    if extension not in allowed:
        names = ", ".join(sorted(e.upper() for e in allowed))
        raise ValidationError({"file": [f"Only these file types are accepted: {names}."]})
    content_type, signature = ALLOWED_TYPES[extension]
    head = upload.stream.read(len(signature))
    upload.stream.seek(0)
    if head != signature:
        raise ValidationError({"file": ["The file content does not match its type."]})
    return filename, content_type
