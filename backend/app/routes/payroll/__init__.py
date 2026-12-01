"""Payroll endpoints (one blueprint, split by concern)."""

from .blueprint import (bp, _org_scope)  # noqa: F401
from .runs import (list_runs, create_run, get_run, change_status, approve, mark_paid)  # noqa: F401
from .payroll_reports import (register, trend, totals, deductions)  # noqa: F401
from .schemes_payslips import (list_schemes, create_scheme, my_payslips, my_payslip)  # noqa: F401
from app.services import employee_service  # noqa: F401 - re-exported
