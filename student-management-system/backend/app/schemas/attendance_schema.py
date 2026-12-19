from datetime import date

from marshmallow import Schema, ValidationError, fields, validate


def _not_future(value):
    if value > date.today():
        raise ValidationError("Attendance date cannot be in the future")


class AttendanceQuerySchema(Schema):
    course_id = fields.Integer(required=True, validate=validate.Range(min=1))
    date = fields.Date(
        required=True,
        data_key="date",
        attribute="attendance_date",
        validate=_not_future,
    )


class AttendanceRecordSchema(Schema):
    student_id = fields.Integer(required=True, validate=validate.Range(min=1))
    status = fields.String(
        required=True,
        validate=validate.OneOf(["present", "absent"]),
    )


class AttendanceSaveSchema(Schema):
    course_id = fields.Integer(required=True, validate=validate.Range(min=1))
    date = fields.Date(
        required=True,
        data_key="date",
        attribute="attendance_date",
        validate=_not_future,
    )
    records = fields.List(
        fields.Nested(AttendanceRecordSchema),
        required=True,
    )
