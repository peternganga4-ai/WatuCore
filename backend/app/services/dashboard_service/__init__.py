"""Dashboard service package: workforce, operations and the combined overview."""

from .workforce import (WEEKDAY_LABELS, MONTHS, _active_employees, headcount,
    headcount_growth, department_distribution, birthdays)  # noqa: F401
from .operations import (attendance_snapshot, leave_snapshot, payroll_snapshot,
    recruitment_snapshot)  # noqa: F401
from .overview import (pending_reviews, announcements, overview)  # noqa: F401
