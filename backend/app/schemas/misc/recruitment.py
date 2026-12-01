"""Recruitment input: jobs, applications, pipeline stages and interviews."""

from marshmallow import fields, validate

from app.models.recruitment import JOB_STATUSES, PIPELINE_STAGES
from app.schemas.base import ApiSchema


class JobSchema(ApiSchema):
    title = fields.String(required=True, validate=validate.Length(min=2, max=160))
    department_id = fields.Integer(load_default=None, allow_none=True, data_key="departmentId")
    location = fields.String(load_default=None, allow_none=True)
    employment_type = fields.String(load_default="Full-time", data_key="type")
    description = fields.String(load_default=None, allow_none=True)
    requirements = fields.String(load_default=None, allow_none=True)
    salary_text = fields.String(load_default=None, allow_none=True, data_key="salaryRange")
    salary_min = fields.Integer(load_default=None, allow_none=True, data_key="salaryMin")
    salary_max = fields.Integer(load_default=None, allow_none=True, data_key="salaryMax")
    positions_available = fields.Integer(load_default=1, validate=validate.Range(min=1, max=500),
                                         data_key="positions")
    deadline = fields.Date(load_default=None, allow_none=True)
    status = fields.String(load_default="Draft", validate=validate.OneOf(JOB_STATUSES))
    hiring_manager_name = fields.String(load_default=None, allow_none=True, data_key="hiringManager")


class JobUpdateSchema(JobSchema):
    title = fields.String(validate=validate.Length(min=2, max=160))
    positions_available = fields.Integer(validate=validate.Range(min=1, max=500),
                                         data_key="positions")
    status = fields.String(validate=validate.OneOf(JOB_STATUSES))


class ApplicationSchema(ApiSchema):
    job_id = fields.Integer(required=True, data_key="jobId")
    name = fields.String(required=True, validate=validate.Length(min=2, max=160))
    email = fields.Email(required=True)
    phone = fields.String(load_default=None, allow_none=True)
    location = fields.String(load_default=None, allow_none=True)
    experience = fields.String(load_default=None, allow_none=True)
    current_employer = fields.String(load_default=None, allow_none=True, data_key="currentEmployer")
    expected_salary = fields.Integer(load_default=None, allow_none=True, data_key="expectedSalary")
    resume_url = fields.String(load_default=None, allow_none=True, data_key="resumeUrl")
    cover_letter = fields.String(load_default=None, allow_none=True, data_key="coverLetter")
    source = fields.String(load_default="Website")
    notes = fields.String(load_default=None, allow_none=True)


class StageSchema(ApiSchema):
    stage = fields.String(required=True, validate=validate.OneOf(PIPELINE_STAGES))
    notes = fields.String(load_default=None, allow_none=True)
    score = fields.Float(load_default=None, allow_none=True, validate=validate.Range(min=0, max=10))
    rejected_reason = fields.String(load_default=None, allow_none=True, data_key="reason")


class InterviewSchema(ApiSchema):
    application_id = fields.Integer(required=True, data_key="applicationId")
    interview_type = fields.String(load_default="Interview", data_key="type")
    scheduled_date = fields.Date(required=True, data_key="date")
    scheduled_time = fields.Time(load_default=None, allow_none=True, data_key="time")
    duration_minutes = fields.Integer(load_default=60, data_key="duration",
                                     validate=validate.Range(min=15, max=480))
    panel = fields.String(load_default=None, allow_none=True)
    mode = fields.String(load_default=None, allow_none=True)
    status = fields.String(load_default="Scheduled")


class InterviewUpdateSchema(ApiSchema):
    status = fields.String(load_default=None, allow_none=True)
    feedback = fields.String(load_default=None, allow_none=True)
    rating = fields.Float(load_default=None, allow_none=True, validate=validate.Range(min=0, max=5))
    panel = fields.String(load_default=None, allow_none=True)
