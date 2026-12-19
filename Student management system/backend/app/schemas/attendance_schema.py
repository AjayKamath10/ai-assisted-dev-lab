from datetime import date

from marshmallow import EXCLUDE, Schema, ValidationError, fields, validate, validates


class AttendanceRecordSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    student_id = fields.Integer(
        required=True,
        strict=False,
        validate=validate.Range(min=1, error="Invalid student"),
        error_messages={"required": "Invalid student", "invalid": "Invalid student"},
    )
    status = fields.String(
        required=True,
        validate=validate.OneOf(
            ["present", "absent"], error="Status must be present or absent"
        ),
        error_messages={
            "required": "Status must be present or absent",
            "null": "Status must be present or absent",
        },
    )


class AttendanceBulkSaveSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    course_id = fields.Integer(
        required=True,
        strict=False,
        validate=validate.Range(min=1, error="Select a course"),
        error_messages={"required": "Select a course", "invalid": "Select a course"},
    )
    date = fields.Date(
        required=True,
        format="%Y-%m-%d",
        error_messages={
            "required": "Enter a valid date",
            "invalid": "Enter a valid date",
            "null": "Enter a valid date",
        },
    )
    records = fields.List(
        fields.Nested(AttendanceRecordSchema),
        required=True,
        error_messages={"required": "Attendance records are required"},
    )

    @validates("date")
    def check_date_not_future(self, value: date, **_kwargs):
        if value > date.today():
            raise ValidationError("Attendance date cannot be in the future")
