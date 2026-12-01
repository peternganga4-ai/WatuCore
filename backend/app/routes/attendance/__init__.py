"""Attendance endpoints (one blueprint, split by concern)."""

from .blueprint import (bp)  # noqa: F401
from .views import (today, overview, trend, rate, calendar, history)  # noqa: F401
from .clocking import (clock_in, clock_out, manual)  # noqa: F401
from . import corrections  # noqa: F401 - registers routes
