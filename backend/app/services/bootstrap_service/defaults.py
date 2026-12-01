"""Default leave types and payroll components for new organisations."""

DEMO_LEAVE_TYPES = [
    {"name": "Annual", "entitlement_days": 21, "is_paid": True, "carry_over": True,
     "max_carry_over_days": 5, "notice_days": 14, "is_statutory": False, "color": "#5B2BEF"},
    {"name": "Sick", "entitlement_days": 14, "is_paid": True, "carry_over": False,
     "notice_days": 0, "requires_attachment": True, "is_statutory": True, "color": "#EF4444"},
    {"name": "Casual", "entitlement_days": 7, "is_paid": True, "carry_over": False,
     "notice_days": 1, "is_statutory": False, "color": "#F59E0B"},
    {"name": "Maternity", "entitlement_days": 90, "is_paid": True, "carry_over": False,
     "notice_days": 30, "is_statutory": True, "color": "#B3245F"},
    {"name": "Paternity", "entitlement_days": 14, "is_paid": True, "carry_over": False,
     "notice_days": 14, "is_statutory": True, "color": "#3B82F6"},
    {"name": "Compassionate", "entitlement_days": 5, "is_paid": True, "carry_over": False,
     "notice_days": 0, "is_statutory": False, "color": "#77758F"},
    {"name": "Study", "entitlement_days": 10, "is_paid": False, "carry_over": False,
     "notice_days": 7, "is_statutory": False, "color": "#16A36A"},
]


DEMO_COMPONENTS = [
    {"code": "WELFARE", "name": "Staff welfare", "kind": "deduction",
     "calculation": "fixed", "amount": 500, "taxable": False, "display_order": 10},
]
