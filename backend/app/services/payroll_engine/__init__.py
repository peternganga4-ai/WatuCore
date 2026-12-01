"""Deterministic Kenyan payroll calculation.

Design rules
------------
1. NO statutory rate is hardcoded in Python. Every band, tier, percentage and
   cap is read from the `statutory_schemes.rules` JSON that applies to the run's
   pay date. Changing the law means inserting a new scheme version — no deploy.
2. Everything is computed in whole KES (Kenyan payroll is paid in shillings), so
   intermediate values are rounded once per component to avoid compounding
   rounding drift.
3. Each payslip stores its computed amounts and the scheme snapshot it used, so
   historical payslips never change when rates change later.
4. The figures produced from the shipped default tables are ILLUSTRATIVE demo
   data for a demo workspace — they are not legal tax advice. The API labels
   them `illustrative: true` until an organisation loads its own verified tables."""

from .schemes import (_money, resolve_scheme, is_illustrative_scheme)  # noqa: F401
from .paye import (compute_paye)  # noqa: F401
from .contributions import (compute_tiered, _simple_contribution, _no_contribution,
    _no_paye)  # noqa: F401
from .payslip_parts import (_component_lines, _statutory, _add_statutory_lines,
    _scheme_snapshot)  # noqa: F401
from .payslip import (compute_employee_payslip)  # noqa: F401
