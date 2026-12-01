"""Input for creating an employee record."""

from marshmallow import fields, validate

from app.models.employee import EMPLOYMENT_STATUSES, EMPLOYMENT_TYPES
from app.schemas.base import ApiSchema
from app.schemas.names import validate_person_name


NAME_RULES = [validate.Length(min=1, max=80), validate_person_name]


class EmployeeCreateSchema(ApiSchema):
    first_name = fields.String(required=True, validate=NAME_RULES, data_key="firstName")
    last_name = fields.String(required=True, validate=NAME_RULES, data_key="lastName")
    email = fields.Email(required=True, validate=validate.Length(max=180))
    phone = fields.String(load_default=None, allow_none=True, validate=validate.Length(max=40))
    employee_number = fields.String(load_default=None, allow_none=True, data_key="employeeId")

    department_id = fields.Integer(load_default=None, allow_none=True, data_key="departmentId")
    position_id = fields.Integer(load_default=None, allow_none=True, data_key="positionId")
    position_title = fields.String(load_default=None, allow_none=True, data_key="position")
    employment_type = fields.String(load_default="Full-time", data_key="employmentType",
                                    validate=validate.OneOf(EMPLOYMENT_TYPES))
    status = fields.String(load_default="Probation", validate=validate.OneOf(EMPLOYMENT_STATUSES))
    joining_date = fields.Date(load_default=None, allow_none=True, data_key="joiningDate")
    probation_end = fields.Date(load_default=None, allow_none=True, data_key="probationEnd")
    contract_type = fields.String(load_default=None, allow_none=True, data_key="contractType")
    manager_id = fields.Integer(load_default=None, allow_none=True, data_key="managerId")
    manager_name = fields.String(load_default=None, allow_none=True, data_key="manager")
    location = fields.String(load_default=None, allow_none=True)
    benefits = fields.String(load_default=None, allow_none=True)

    gender = fields.String(load_default=None, allow_none=True, validate=validate.Length(max=30))
    dob = fields.Date(load_default=None, allow_none=True)
    nationality = fields.String(load_default=None, allow_none=True)
    national_id = fields.String(load_default=None, allow_none=True, data_key="nationalId")
    kra_pin = fields.String(load_default=None, allow_none=True, data_key="kraPin")
    nssf_number = fields.String(load_default=None, allow_none=True, data_key="nssfNumber")
    sha_number = fields.String(load_default=None, allow_none=True, data_key="shaNumber")
    address = fields.String(load_default=None, allow_none=True)
    county = fields.String(load_default=None, allow_none=True)

    basic_salary = fields.Integer(load_default=0, validate=validate.Range(min=0), data_key="basicSalary")
    allowances = fields.Integer(load_default=0, validate=validate.Range(min=0))
    salary_frequency = fields.String(load_default="Monthly", data_key="salaryFrequency")
    bank_name = fields.String(load_default=None, allow_none=True, data_key="bankName")
    bank_account = fields.String(load_default=None, allow_none=True, data_key="bankAccount")

    emergency_name = fields.String(load_default=None, allow_none=True, data_key="emergencyName")
    emergency_relationship = fields.String(load_default=None, allow_none=True, data_key="emergencyRelationship")
    emergency_phone = fields.String(load_default=None, allow_none=True, data_key="emergencyPhone")

    skills = fields.Raw(load_default=None, allow_none=True)
    notes = fields.String(load_default=None, allow_none=True)
    avatar = fields.String(load_default=None, allow_none=True)
