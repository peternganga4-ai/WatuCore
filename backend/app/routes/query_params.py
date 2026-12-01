"""Strict, bounded query-string parsing.

Rules:
- A malformed value (e.g. "abc", "1.5") is a 422, never a silent default and
  never a 500.
- Every integer must fit a PostgreSQL INTEGER column; a larger id would make
  the database raise and the request fail with a 500.
- Named parameters have sensible ranges (below). "limit" must be at least 1
  and is capped at MAX_LIMIT, so no list endpoint returns unbounded data.
- Flag parameters accept 1/0 and true/false.
"""

from app.core.errors import ValidationError

PG_INT_MAX = 2_147_483_647
MAX_LIMIT = 100
FLAGS = {"unread", "unreadOnly", "includeInactive", "upcoming"}
BOUNDS = {  # name: (minimum, maximum); any other name is an id-like value
    "page": (1, 10_000), "perPage": (1, 200), "per_page": (1, 200),
    "days": (1, 366), "months": (1, 36), "year": (2000, 2100), "month": (1, 12),
}


def _invalid(name: str, message: str) -> ValidationError:
    return ValidationError({name: [message]}, message=f"Invalid '{name}' parameter: {message}")


def parse_int(name: str, raw, default=None):
    if raw is None:
        return default
    text = str(raw).strip().lower()
    if name in FLAGS:
        if text in ("1", "true", "yes"):
            return 1
        if text in ("0", "false", "no"):
            return 0
        raise _invalid(name, "Use 1 or 0.")
    try:
        number = int(text, 10)
    except ValueError:
        raise _invalid(name, "Must be a whole number.") from None
    if name == "limit":
        if number < 1:
            raise _invalid(name, "Must be at least 1.")
        return min(number, MAX_LIMIT)
    low, high = BOUNDS.get(name, (1, PG_INT_MAX))
    if not low <= number <= high:
        raise _invalid(name, f"Must be between {low} and {high}.")
    return number
