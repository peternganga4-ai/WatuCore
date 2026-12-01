"""Dashboard endpoints (one blueprint, split by audience)."""

from .blueprint import (bp, _principal)  # noqa: F401
from .organisation_view import (summary, headcount, employment_mix, activity, events)  # noqa: F401
from .employee_view import (employee)  # noqa: F401
