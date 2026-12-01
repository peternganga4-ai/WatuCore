"""Employee, department and position endpoints (one blueprint, split by concern)."""

from .blueprint import (bp, _principal)  # noqa: F401
from .records import (list_employees, create_employee, get_employee, update_employee,
    deactivate_employee, delete_employee)  # noqa: F401
from .employee_activity import (employee_leave_balances, employee_payslips,
    employee_payslip, employee_goals, create_employee_goal, employee_growth)  # noqa: F401
from .structure import (list_departments, create_department, update_department,
    list_positions)  # noqa: F401
from . import self_service  # noqa: F401 - registers routes
from app.routes.common import date_param  # noqa: F401 - re-exported
