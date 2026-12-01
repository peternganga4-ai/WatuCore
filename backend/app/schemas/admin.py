from marshmallow import fields, validate

from app.core.permissions import Role
from app.schemas.base import ApiSchema
from app.schemas.passwords import new_password_field


class UserInviteSchema(ApiSchema):
    name = fields.String(required=True, validate=validate.Length(min=2, max=160))
    email = fields.Email(required=True)
    # Known roles only (unknown -> 422); who may assign which is decided by
    # core/role_delegation (e.g. super_admin -> 403), never by this schema.
    role = fields.String(required=True, validate=validate.OneOf(Role.values()))
    title = fields.String(load_default=None, allow_none=True)
    employee_id = fields.Integer(load_default=None, allow_none=True, data_key="employeeRef")
    password = new_password_field(load_default=None, allow_none=True)


class UserPasswordResetSchema(ApiSchema):
    # Admin-chosen passwords follow the same policy as user-chosen ones.
    password = new_password_field(required=True)


class OrganisationStatusSchema(ApiSchema):
    status = fields.String(required=True)


class SubscriptionSchema(ApiSchema):
    plan = fields.String(required=True, data_key="planCode")
    seats = fields.Integer(required=True, validate=validate.Range(min=1, max=100000))


class IntegrationUpdateSchema(ApiSchema):
    connected = fields.Boolean(required=True)
    config = fields.Dict(load_default=dict)


class SystemSettingSchema(ApiSchema):
    key = fields.String(required=True, validate=validate.Length(min=1, max=80))
    value = fields.Raw(allow_none=True)
    type = fields.String(load_default="string", validate=validate.OneOf(["string", "boolean", "integer", "float"]))
    group = fields.String(load_default="general", validate=validate.Length(max=40))
    description = fields.String(load_default=None, allow_none=True, validate=validate.Length(max=300))
