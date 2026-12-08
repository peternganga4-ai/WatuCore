"""Performance input: review cycles, reviews and goals."""

from marshmallow import fields, validate

from app.schemas.base import ApiSchema
from app.services.performance_service.cycles import INT_COLUMN_MAX


class CycleSchema(ApiSchema):
    # ReviewCycle has no type/description columns yet, so those inputs are ignored (EXCLUDE).
    name = fields.String(required=True, validate=validate.Length(min=3, max=60))
    starts_on = fields.Date(required=True, data_key="startDate")
    ends_on = fields.Date(required=True, data_key="endDate")


class ReviewSchema(ApiSchema):
    employee_id = fields.Integer(required=True, data_key="employeeRef")
    cycle_id = fields.Integer(load_default=None, allow_none=True, data_key="cycleId")
    cycle = fields.String(load_default=None, allow_none=True)
    reviewer_ref = fields.Integer(load_default=None, allow_none=True, data_key="reviewerRef")
    reviewer = fields.String(load_default=None, allow_none=True)
    score = fields.Float(load_default=None, allow_none=True, validate=validate.Range(min=0, max=5))
    feedback = fields.String(load_default=None, allow_none=True)
    due = fields.Date(load_default=None, allow_none=True)
    competencies = fields.Dict(load_default=None, allow_none=True)


class ReviewUpdateSchema(ApiSchema):
    score = fields.Float(load_default=None, allow_none=True, validate=validate.Range(min=0, max=5))
    status = fields.String(load_default=None, allow_none=True,
                           validate=validate.OneOf(["Pending", "In Progress", "Reviewed", "Completed"]))
    feedback = fields.String(load_default=None, allow_none=True)
    employee_comment = fields.String(load_default=None, allow_none=True, data_key="employeeComment")
    competencies = fields.Dict(load_default=None, allow_none=True)


class GoalSchema(ApiSchema):
    title = fields.String(required=True, validate=validate.Length(min=3, max=240))
    description = fields.String(load_default=None, allow_none=True)
    progress = fields.Integer(load_default=0, validate=validate.Range(min=0, max=100))
    weight = fields.Integer(load_default=10, validate=validate.Range(min=1, max=100))
    due_on = fields.Date(load_default=None, allow_none=True, data_key="due")
    status = fields.String(load_default="Not Started")
    employee_ref = fields.Integer(load_default=None, allow_none=True, data_key="employeeRef")
    # strict: booleans, strings and floats are refused, not coerced; fixed after creation.
    cycle_id = fields.Integer(load_default=None, allow_none=True, strict=True, data_key="cycleId",
                              validate=validate.Range(min=1, max=INT_COLUMN_MAX))
