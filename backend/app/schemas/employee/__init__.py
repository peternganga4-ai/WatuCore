"""Employee and department input schemas."""

from .create import (NAME_RULES, EmployeeCreateSchema)  # noqa: F401
from .update import (EmergencySchema, EmployeeUpdateSchema, DeactivateSchema)  # noqa: F401
from .departments import (DepartmentSchema, DepartmentUpdateSchema)  # noqa: F401
from marshmallow import validates_schema  # noqa: F401 - re-exported
from marshmallow import ValidationError as MarshmallowValidationError  # noqa: F401 - re-exported
