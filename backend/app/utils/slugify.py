import re
import unicodedata

from sqlalchemy import func

from app.extensions import db


def slugify(value: str) -> str:
    text = unicodedata.normalize("NFKD", str(value or "")).encode("ascii", "ignore").decode()
    text = re.sub(r"[^a-zA-Z0-9]+", "-", text).strip("-").lower()
    return text or "workspace"


def unique_slug(value: str, model, column=None, max_length: int = 60) -> str:
    """Return a slug no other row of `model` already uses (adds -2, -3, ...)."""
    column = column if column is not None else model.slug
    base = slugify(value)[: max_length - 4]
    candidate = base
    suffix = 2
    while db.session.query(model.id).filter(func.lower(column) == candidate).first():
        candidate = f"{base}-{suffix}"
        suffix += 1
    return candidate
