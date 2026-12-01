from marshmallow import fields, validate, validates_schema, ValidationError as MarshmallowValidationError

from app.schemas.base import ApiSchema


class PayrollRunSchema(ApiSchema):
    """Payload of POST /payroll/runs — {period, payDate}."""

    period = fields.String(required=True, validate=validate.Length(min=4, max=40))
    pay_date = fields.Date(load_default=None, allow_none=True, data_key="payDate")
    notes = fields.String(load_default=None, allow_none=True, validate=validate.Length(max=1000))
    include_employee_ids = fields.List(fields.Integer(), load_default=None, allow_none=True,
                                       data_key="employeeRefs")


class RunStatusSchema(ApiSchema):
    status = fields.String(load_default=None, allow_none=True,
                           validate=validate.OneOf(["Draft", "Processing", "Pending Approval",
                                                    "Approved", "Paid", "Cancelled"]))
    notes = fields.String(load_default=None, allow_none=True)


class StatutorySchemeSchema(ApiSchema):
    """Upserting a statutory scheme always creates a NEW version rather than
    editing history, so already-paid periods keep their original maths."""

    code = fields.String(required=True, validate=validate.OneOf(["PAYE", "NSSF", "SHA", "AHL"]))
    name = fields.String(required=True, validate=validate.Length(min=3, max=120))
    method = fields.String(load_default="progressive",
                           validate=validate.OneOf(["progressive", "capped_rate", "flat_rate",
                                                    "fixed", "none"]))
    employee_rate = fields.Float(load_default=None, allow_none=True, data_key="employeeRate")
    employer_rate = fields.Float(load_default=None, allow_none=True, data_key="employerRate")
    effective_from = fields.Date(required=True, data_key="effectiveFrom")
    rules = fields.Dict(load_default=dict)
    notes = fields.String(load_default=None, allow_none=True)
    source_reference = fields.String(load_default=None, allow_none=True, data_key="sourceReference")
    enabled = fields.Boolean(load_default=True)

    @validates_schema
    def check(self, data, **kwargs):
        rules = data.get("rules") or {}
        if data["code"] == "PAYE" and "bands" not in rules:
            raise MarshmallowValidationError({"rules": ["PAYE requires a 'bands' list."]})
        if data["code"] in {"NSSF", "SHA", "AHL"} and "tiers" not in rules and "max_base" not in rules and not rules:
            raise MarshmallowValidationError({"rules": ["Provide tiers or a maximum base for this scheme."]})
