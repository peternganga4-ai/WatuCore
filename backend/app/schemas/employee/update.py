"""Input for editing or deactivating an employee record."""

from marshmallow import fields, validate

from app.models.employee import EMPLOYMENT_STATUSES, EMPLOYMENT_TYPES
from app.schemas.base import ApiSchema
from .create import NAME_RULES


class EmergencySchema(ApiSchema):
    name = fields.String(load_default=None, allow_none=True)
    relationship = fields.String(load_default=None, allow_none=True)
    phone = fields.String(load_default=None, allow_none=True)


class EmployeeUpdateSchema(ApiSchema):
    """Partial update — every field optional. `employeeNumber` can never be
    changed through the API (it is tied to payroll history)."""

    first_name = fields.String(validate=NAME_RULES, data_key="firstName")
    last_name = fields.String(validate=NAME_RULES, data_key="lastName")
    email = fields.Email(validate=validate.Length(max=180))
    phone = fields.String(allow_none=True, validate=validate.Length(max=40))

    department_id = fields.Integer(allow_none=True, data_key="departmentId")
    position_id = fields.Integer(allow_none=True, data_key="positionId")
    position_title = fields.String(allow_none=True, data_key="position")
    employment_type = fields.String(data_key="employmentType",
                                    validate=validate.OneOf(EMPLOYMENT_TYPES))
    status = fields.String(validate=validate.OneOf(EMPLOYMENT_STATUSES))
    joining_date = fields.Date(allow_none=True, data_key="joiningDate")
    probation_end = fields.Date(allow_none=True, data_key="probationEnd")
    contract_type = fields.String(allow_none=True, data_key="contractType")
    manager_id = fields.Integer(allow_none=True, data_key="managerId")
    manager_name = fields.String(allow_none=True, data_key="manager")
    location = fields.String(allow_none=True)
    benefits = fields.String(allow_none=True)

    gender = fields.String(allow_none=True)
    dob = fields.Date(allow_none=True)
    nationality = fields.String(allow_none=True)
    national_id = fields.String(allow_none=True, data_key="nationalId")
    kra_pin = fields.String(allow_none=True, data_key="kraPin")
    nssf_number = fields.String(allow_none=True, data_key="nssfNumber")
    sha_number = fields.String(allow_none=True, data_key="shaNumber")
    address = fields.String(allow_none=True)
    county = fields.String(allow_none=True)
    personal_email = fields.Email(allow_none=True, data_key="personalEmail",
                                  validate=validate.Length(max=180))

    basic_salary = fields.Integer(validate=validate.Range(min=0), data_key="basicSalary")
    allowances = fields.Integer(validate=validate.Range(min=0))
    salary_frequency = fields.String(data_key="salaryFrequency")
    bank_name = fields.String(allow_none=True, data_key="bankName")
    bank_account = fields.String(allow_none=True, data_key="bankAccount")

    emergency = fields.Nested(EmergencySchema, allow_none=True)
    emergency_name = fields.String(allow_none=True)
    emergency_relationship = fields.String(allow_none=True)
    emergency_phone = fields.String(allow_none=True)

    skills = fields.Raw(allow_none=True)
    notes = fields.String(allow_none=True)
    avatar = fields.String(allow_none=True)


class DeactivateSchema(ApiSchema):
    reason = fields.String(load_default=None, allow_none=True, validate=validate.Length(max=500))
    effective_date = fields.Date(load_default=None, allow_none=True, data_key="effectiveDate")
