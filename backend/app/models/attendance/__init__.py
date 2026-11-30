"""Attendance models: daily records and work schedules."""

from .record import (ATTENDANCE_STATUSES, AttendanceRecord)  # noqa: F401
from .schedule import (WorkSchedule)  # noqa: F401
from .correction import (CORRECTION_KINDS, CORRECTION_STATUSES,  # noqa: F401
                         AttendanceCorrection)
