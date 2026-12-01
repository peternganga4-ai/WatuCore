"""Notification and announcement endpoints (one blueprint, split by concern)."""

from .blueprint import bp  # noqa: F401
from . import notifications, announcements, engagement  # noqa: F401 - registers routes
