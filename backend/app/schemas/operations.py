from marshmallow import fields, validate, validates_schema, ValidationError as MarshmallowValidationError

from app.schemas.base import ApiSchema


# ---------------------------------------------------------------------------
# Attendance
# ---------------------------------------------------------------------------
class ClockSchema(ApiSchema):
    """Clock in/out. `employeeId` accepted for demo accounts that are not linked
    to an employee record; it is ignored for ordinary employees, who can only
    clock themselves."""

    employee_id = fields.Integer(load_default=None, allow_none=True, data_key="employeeId")
    note = fields.String(load_default=None, allow_none=True, validate=validate.Length(max=500))
    source = fields.String(load_default="web", validate=validate.OneOf(["web", "mobile", "biometric"]))


class ManualAttendanceSchema(ApiSchema):
    employee_id = fields.Integer(required=True, data_key="employeeRef")
    date = fields.Date(required=True)
    check_in = fields.Time(required=True, data_key="checkIn")
    check_out = fields.Time(load_default=None, allow_none=True, data_key="checkOut")
    hours = fields.Float(load_default=None, allow_none=True, validate=validate.Range(min=0, max=24))
    # Present/Late come from the check-in; Remote is the only status HR may choose.
    status = fields.String(load_default=None, allow_none=True, validate=validate.OneOf(
        ["Remote"], error="Only Remote can be chosen; Present and Late are worked out."))
    note = fields.String(load_default=None, allow_none=True, validate=validate.Length(max=500))


# ---------------------------------------------------------------------------
# Leave
# ---------------------------------------------------------------------------
class LeaveRequestSchema(ApiSchema):
    """Matches LeavePage's submit payload: {type, start, end, days, reason, handover}.

    `days` from the browser is treated as a hint only — the server always
    recomputes it from the dates and the organisation's working calendar.
    """

    type = fields.String(load_default=None, allow_none=True)
    type_id = fields.Integer(load_default=None, allow_none=True, data_key="typeId")
    start_date = fields.Date(required=True, data_key="start")
    end_date = fields.Date(required=True, data_key="end")
    days = fields.Float(load_default=None, allow_none=True)
    reason = fields.String(load_default=None, allow_none=True, validate=validate.Length(max=2000))
    handover = fields.String(load_default=None, allow_none=True, validate=validate.Length(max=2000))
    attachment = fields.String(load_default=None, allow_none=True, validate=validate.Length(max=500))
    employee_id = fields.Integer(load_default=None, allow_none=True, data_key="employeeRef")

    @validates_schema
    def check(self, data, **kwargs):
        if data["end_date"] < data["start_date"]:
            raise MarshmallowValidationError({"end": ["The end date cannot be before the start date."]})
        if not (data.get("type") or data.get("type_id")):
            raise MarshmallowValidationError({"type": ["Choose a leave type."]})


class LeaveTypeUpdateSchema(ApiSchema):
    """Partial edit of a leave type — same fields as create, all optional."""

    name = fields.String(validate=validate.Length(min=2, max=60))
    entitlement = fields.Float(validate=validate.Range(min=0, max=365))
    paid = fields.Boolean()
    carry_over = fields.Boolean(data_key="carryOver")
    max_carry_over = fields.Float(data_key="maxCarryOver")
    notice_days = fields.Integer(data_key="noticeDays")
    requires_attachment = fields.Boolean(data_key="requiresAttachment")
    color = fields.String()
    is_active = fields.Boolean(data_key="isActive")


class LeaveDecisionSchema(ApiSchema):
    decision = fields.String(required=True, validate=validate.OneOf(["Approved", "Rejected", "approved", "rejected"]))
    comment = fields.String(load_default=None, allow_none=True, validate=validate.Length(max=1000))

    @property
    def normalised_decision(self) -> str:
        return self._decision.capitalize() if self._decision else ""


class LeaveTypeSchema(ApiSchema):
    name = fields.String(required=True, validate=validate.Length(min=2, max=60))
    entitlement = fields.Float(load_default=21, validate=validate.Range(min=0, max=365))
    paid = fields.Boolean(load_default=True)
    carry_over = fields.Boolean(load_default=False, data_key="carryOver")
    max_carry_over = fields.Float(load_default=0, data_key="maxCarryOver")
    notice_days = fields.Integer(load_default=0, data_key="noticeDays")
    requires_attachment = fields.Boolean(load_default=False, data_key="requiresAttachment")
    color = fields.String(load_default="#5B2BEF")
