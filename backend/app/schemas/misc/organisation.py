"""Organisation settings and profile input."""

from marshmallow import fields, validate

from app.schemas.base import ApiSchema


class OrganisationSettingsSchema(ApiSchema):
    """Partial settings patch — deep-merged so one tab never wipes another."""

    currency = fields.String(allow_none=True)
    date_format = fields.String(allow_none=True, data_key="dateFormat")
    timezone = fields.String(allow_none=True)
    work_day_start = fields.String(allow_none=True, data_key="workDayStart")
    work_day_end = fields.String(allow_none=True, data_key="workDayEnd")
    late_grace_minutes = fields.Integer(allow_none=True, data_key="lateGraceMinutes")
    pay_cycle = fields.String(allow_none=True, data_key="payCycle")
    primary_color = fields.String(allow_none=True, data_key="primaryColor")
    password_min_length = fields.Integer(allow_none=True, data_key="passwordMinLength")
    require_2fa = fields.Boolean(allow_none=True, data_key="require2fa")
    session_timeout_minutes = fields.Integer(allow_none=True, data_key="sessionTimeoutMinutes")
    notifications = fields.Dict(allow_none=True)
    branding = fields.Dict(allow_none=True)


class OrganisationProfileSchema(ApiSchema):
    name = fields.String(validate=validate.Length(min=2, max=160))
    legal_name = fields.String(allow_none=True, data_key="legalName")
    industry = fields.String(allow_none=True)
    kra_pin = fields.String(allow_none=True, data_key="kraPin")
    registration_no = fields.String(allow_none=True, data_key="registrationNo")
    address = fields.String(allow_none=True)
    phone = fields.String(allow_none=True)
    email = fields.Email(allow_none=True)
    website = fields.String(allow_none=True)
    logo = fields.String(allow_none=True)
