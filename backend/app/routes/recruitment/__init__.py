"""Recruitment endpoints (one blueprint, split by concern)."""

from .blueprint import (bp, _org)  # noqa: F401
from .jobs import (list_jobs, create_job, get_job, update_job, delete_job)  # noqa: F401
from .applications import (list_applications, create_application, get_application,
    move_stage, pipeline)  # noqa: F401
from .interviews import (list_interviews, upcoming_interviews, create_interview,
    update_interview)  # noqa: F401
