from marshmallow import Schema, fields, validate

from app.schemas.student_schema import DepartmentReadSchema

COURSE_CODE_PATTERN = r"^[A-Za-z]{2,4}[0-9]{3}$"


class CoursesQuerySchema(Schema):
    q = fields.String(load_default="", validate=validate.Length(max=120))
    department_id = fields.Integer(
        load_default=None,
        allow_none=True,
        validate=validate.Range(min=1),
    )
    semester = fields.Integer(
        load_default=None,
        allow_none=True,
        validate=validate.Range(min=1, max=8),
    )
    page = fields.Integer(load_default=1, validate=validate.Range(min=1))
    per_page = fields.Integer(
        load_default=10,
        validate=validate.Range(min=1, max=50),
    )


class CourseCreateSchema(Schema):
    code = fields.String(
        required=True,
        validate=validate.Regexp(
            COURSE_CODE_PATTERN,
            error="Code looks like CS301",
        ),
    )
    title = fields.String(
        required=True,
        validate=validate.Length(
            min=3,
            max=100,
            error="Title must be 3-100 characters",
        ),
    )
    credits = fields.Integer(
        required=True,
        validate=validate.Range(min=1, max=6, error="Credits must be between 1 and 6"),
    )
    department_id = fields.Integer(
        required=True,
        validate=validate.Range(min=1),
        error_messages={"required": "Select a department"},
    )
    semester = fields.Integer(
        required=True,
        validate=validate.Range(min=1, max=8, error="Semester must be between 1 and 8"),
    )
    description = fields.String(
        load_default=None,
        allow_none=True,
        validate=validate.Length(max=500),
    )


class CourseUpdateSchema(Schema):
    class Meta:
        unknown = "exclude"

    title = fields.String(
        required=True,
        validate=validate.Length(
            min=3,
            max=100,
            error="Title must be 3-100 characters",
        ),
    )
    credits = fields.Integer(
        required=True,
        validate=validate.Range(min=1, max=6, error="Credits must be between 1 and 6"),
    )
    department_id = fields.Integer(
        required=True,
        validate=validate.Range(min=1),
        error_messages={"required": "Select a department"},
    )
    semester = fields.Integer(
        required=True,
        validate=validate.Range(min=1, max=8, error="Semester must be between 1 and 8"),
    )
    description = fields.String(
        load_default=None,
        allow_none=True,
        validate=validate.Length(max=500),
    )


class CourseReadSchema(Schema):
    id = fields.Integer()
    code = fields.String()
    title = fields.String()
    credits = fields.Integer()
    semester = fields.Integer()
    description = fields.String(allow_none=True)
    department = fields.Nested(DepartmentReadSchema)
    enrollment_count = fields.Method("count_enrollments")

    @staticmethod
    def count_enrollments(course):
        return len(course.enrollments)
