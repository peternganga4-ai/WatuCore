"""Employee document endpoints (one blueprint, split by concern)."""

from .blueprint import bp  # noqa: F401
from . import files, requests  # noqa: F401 - registers routes
