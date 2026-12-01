from marshmallow import fields, validate, validates_schema, ValidationError as MarshmallowValidationError

from app.core.permissions import Role
from app.schemas.base import ApiSchema
from app.schemas.passwords import new_password_field, validate_new_password


class LoginSchema(ApiSchema):
    email = fields.Email(required=True, validate=validate.Length(max=180))
    # No policy check at login: older passwords must keep working. Oversized
    # passwords are refused by User.check_password as an ordinary wrong password.
    password = fields.String(required=True, validate=validate.Length(min=1, max=200))


class RegisterCompanySchema(ApiSchema):
    """Payload of the public 'create your organisation' form.

    A caller can never choose their own role here — the created account is always
    the pending company administrator for the new tenant.
    """

    company_name = fields.String(required=True, validate=validate.Length(min=2, max=160), data_key="companyName")
    industry = fields.String(load_default=None, allow_none=True, validate=validate.Length(max=120))
    company_size = fields.String(load_default=None, allow_none=True, data_key="companySize")
    country = fields.String(load_default="Kenya", validate=validate.Length(max=80))
    address = fields.String(load_default=None, allow_none=True, validate=validate.Length(max=300))
    phone = fields.String(load_default=None, allow_none=True, validate=validate.Length(max=40))
    website = fields.String(load_default=None, allow_none=True, validate=validate.Length(max=180))

    name = fields.String(load_default=None, allow_none=True, data_key="fullName")
    first_name = fields.String(load_default=None, allow_none=True, data_key="firstName")
    last_name = fields.String(load_default=None, allow_none=True, data_key="lastName")
    email = fields.Email(required=True, validate=validate.Length(max=180))
    password = new_password_field(required=True)
    job_title = fields.String(load_default=None, allow_none=True, data_key="jobTitle")

    @staticmethod
    def _password_strength(value: str):
        # Kept for auth_service.activate_invitation, which re-checks outside a schema.
        validate_new_password(value)

    @validates_schema
    def check(self, data, **kwargs):
        if not (data.get("name") or (data.get("first_name") and data.get("last_name"))):
            raise MarshmallowValidationError(
                {"fullName": ["Enter the administrator's full name."]}
            )


class RefreshSchema(ApiSchema):
    refresh_token = fields.String(required=False, load_default=None, data_key="refreshToken")


class InvitationActivationSchema(ApiSchema):
    token = fields.String(required=True, validate=validate.Length(min=20, max=256))
    password = new_password_field(required=True)


class ChangePasswordSchema(ApiSchema):
    current_password = fields.String(required=True, data_key="currentPassword")
    new_password = new_password_field(required=True, data_key="newPassword")

    @validates_schema
    def check(self, data, **kwargs):
        if data.get("current_password") == data.get("new_password"):
            raise MarshmallowValidationError(
                {"newPassword": ["Choose a password different from the current one."]}
            )


class ProfileUpdateSchema(ApiSchema):
    name = fields.String(validate=validate.Length(min=2, max=160))
    title = fields.String(allow_none=True, validate=validate.Length(max=160))
    phone = fields.String(allow_none=True, validate=validate.Length(max=40))
    avatar = fields.String(allow_none=True, validate=validate.Length(max=500))


VALID_ROLES = Role.values()


class InviteUserSchema(ApiSchema):
    name = fields.String(required=True, validate=validate.Length(min=2, max=160))
    email = fields.Email(required=True)
    role = fields.String(required=True, validate=validate.OneOf(VALID_ROLES))
    title = fields.String(load_default=None, allow_none=True)
    department_id = fields.Integer(load_default=None, allow_none=True, data_key="departmentId")
    employee_id = fields.Integer(load_default=None, allow_none=True, data_key="employeeRef")
    password = new_password_field(load_default=None, allow_none=True)


class UserUpdateSchema(ApiSchema):
    name = fields.String(validate=validate.Length(min=2, max=160))
    role = fields.String(validate=validate.OneOf(VALID_ROLES))
    status = fields.String(validate=validate.OneOf(["Active", "Inactive", "Suspended"]))
    title = fields.String(allow_none=True)
    is_active = fields.Boolean(data_key="isActive")
    # Link (an id) or unlink (null) the employee record; rules in services/employee_links.
    employee_id = fields.Integer(allow_none=True, data_key="employeeRef")
