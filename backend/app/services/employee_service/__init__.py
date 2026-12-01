"""Employee service package: scoping, listing, creation, updates, departments."""

from .scoping import (SALARY_FIELDS, scope_query, get_scoped, resolve_employee,
    next_employee_number, _validated_department, _validated_position)  # noqa: F401
from .listing import (list_employees, employee_profile, _tenure_months)  # noqa: F401
from .records import (_new_employee_record, _seed_leave_balances)  # noqa: F401
from .creation import (create_employee)  # noqa: F401
from .changes import update_employee  # noqa: F401
from .deactivation import deactivate_employee  # noqa: F401
from .departments import (list_departments, create_department, update_department,
    list_positions)  # noqa: F401
from .change_requests import (APPROVAL_FIELDS, request_change,  # noqa: F401
    list_change_requests)
from .change_review import cancel_change, decide_change  # noqa: F401
