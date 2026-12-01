"""Input for creating and editing departments."""

from marshmallow import fields, validate

from app.schemas.base import ApiSchema


class DepartmentSchema(ApiSchema):
    name = fields.String(required=True, validate=validate.Length(min=2, max=120))
    code = fields.String(load_default=None, allow_none=True, validate=validate.Length(max=20))
    description = fields.String(load_default=None, allow_none=True)
    color = fields.String(load_default="#5B2BEF", validate=validate.Length(max=20))
    head_employee_id = fields.Integer(load_default=None, allow_none=True, data_key="headId")
    cost_centre = fields.String(load_default=None, allow_none=True, data_key="costCentre")


class DepartmentUpdateSchema(ApiSchema):
    name = fields.String(validate=validate.Length(min=2, max=120))
    code = fields.String(allow_none=True)
    description = fields.String(allow_none=True)
    color = fields.String()
    head_employee_id = fields.Integer(allow_none=True, data_key="headId")
    cost_centre = fields.String(allow_none=True, data_key="costCentre")
    is_active = fields.Boolean(data_key="isActive")
