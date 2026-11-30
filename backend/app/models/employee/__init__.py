"""Employee model package (model, personal-detail columns, serialisation)."""

from app.models.employee.model import EMPLOYMENT_STATUSES, EMPLOYMENT_TYPES, Employee  # noqa: F401
from app.models.employee.change_request import (  # noqa: F401
    CHANGE_REQUEST_STATUSES, EmployeeChangeRequest)
