import re

from marshmallow import EXCLUDE, Schema, ValidationError, fields, pre_load, validate, validates

COURSE_CODE_REGEX = re.compile(r"^[A-Z]{2,4}\d{3}$")


class CourseBaseSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    title = fields.String(
        required=True,
        validate=validate.Length(
            min=3, max=100, error="Title must be 3-100 characters"
        ),
        error_messages={
            "required": "Title must be 3-100 characters",
            "null": "Title must be 3-100 characters",
        },
    )
    credits = fields.Integer(
        required=True,
        strict=False,
        validate=validate.Range(
            min=1, max=6, error="Credits must be between 1 and 6"
        ),
        error_messages={
            "required": "Credits must be between 1 and 6",
            "invalid": "Credits must be between 1 and 6",
            "null": "Credits must be between 1 and 6",
        },
    )
    department_id = fields.Integer(
        required=True,
        strict=False,
        validate=validate.Range(min=1, error="Select a department"),
        error_messages={
            "required": "Select a department",
            "invalid": "Select a department",
            "null": "Select a department",
        },
    )
    semester = fields.Integer(
        required=True,
        strict=False,
        validate=validate.Range(
            min=1, max=8, error="Semester must be between 1 and 8"
        ),
        error_messages={
            "required": "Semester must be between 1 and 8",
            "invalid": "Semester must be between 1 and 8",
            "null": "Semester must be between 1 and 8",
        },
    )
    description = fields.String(
        allow_none=True,
        load_default=None,
        validate=validate.Length(max=500, error="Description must be at most 500 characters"),
    )

    @pre_load
    def normalize_fields(self, data, **_kwargs):
        if not isinstance(data, dict):
            return data
        cleaned = dict(data)
        if isinstance(cleaned.get("title"), str):
            cleaned["title"] = cleaned["title"].strip()
        if isinstance(cleaned.get("description"), str):
            stripped = cleaned["description"].strip()
            cleaned["description"] = stripped if stripped else None
        return cleaned


class CourseCreateSchema(CourseBaseSchema):
    code = fields.String(
        required=True,
        error_messages={
            "required": "Code looks like CS301",
            "null": "Code looks like CS301",
        },
    )

    @pre_load
    def normalize_code(self, data, **_kwargs):
        if isinstance(data, dict) and isinstance(data.get("code"), str):
            data = dict(data)
            data["code"] = data["code"].strip().upper()
        return data

    @validates("code")
    def check_code(self, value: str, **_kwargs):
        if not COURSE_CODE_REGEX.match(value):
            raise ValidationError("Code looks like CS301")


class CourseUpdateSchema(CourseBaseSchema):
    pass


class EnrollmentCreateSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    student_id = fields.Integer(
        required=True,
        strict=False,
        validate=validate.Range(min=1, error="Select a student"),
        error_messages={
            "required": "Select a student",
            "invalid": "Select a student",
            "null": "Select a student",
        },
    )
    course_id = fields.Integer(
        required=True,
        strict=False,
        validate=validate.Range(min=1, error="Select a course"),
        error_messages={
            "required": "Select a course",
            "invalid": "Select a course",
            "null": "Select a course",
        },
    )
