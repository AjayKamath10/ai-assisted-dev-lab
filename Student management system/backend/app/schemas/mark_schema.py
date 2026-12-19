from marshmallow import EXCLUDE, Schema, ValidationError, fields, validate, validates_schema

ALLOWED_EXAM_TYPES = ("internal_1", "internal_2", "assignment", "final")


class MarkRecordSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    student_id = fields.Integer(
        required=True,
        strict=False,
        validate=validate.Range(min=1, error="Invalid student"),
        error_messages={"required": "Invalid student", "invalid": "Invalid student"},
    )
    obtained_marks = fields.Float(
        required=True,
        error_messages={
            "required": "Enter valid marks",
            "invalid": "Enter valid marks",
            "null": "Enter valid marks",
        },
    )


class MarkBulkSaveSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    course_id = fields.Integer(
        required=True,
        strict=False,
        validate=validate.Range(min=1, error="Select a course"),
        error_messages={"required": "Select a course", "invalid": "Select a course"},
    )
    exam_type = fields.String(
        required=True,
        validate=validate.OneOf(
            ALLOWED_EXAM_TYPES,
            error="Exam type must be one of internal_1, internal_2, assignment, final",
        ),
        error_messages={
            "required": "Select an assessment type",
            "null": "Select an assessment type",
        },
    )
    max_marks = fields.Integer(
        required=True,
        strict=False,
        validate=validate.Range(min=1, max=100, error="Max marks must be 1-100"),
        error_messages={
            "required": "Max marks must be 1-100",
            "invalid": "Max marks must be 1-100",
            "null": "Max marks must be 1-100",
        },
    )
    records = fields.List(
        fields.Nested(MarkRecordSchema),
        required=True,
        error_messages={"required": "Mark records are required"},
    )

    @validates_schema
    def check_obtained_marks_range(self, data, **_kwargs):
        max_marks = data.get("max_marks")
        records = data.get("records", [])
        if max_marks is None:
            return
        errors = {}
        for idx, rec in enumerate(records):
            obtained = rec.get("obtained_marks")
            if obtained is not None and (obtained < 0 or obtained > max_marks):
                errors[f"records.{idx}.obtained_marks"] = (
                    f"Marks must be between 0 and {max_marks}"
                )
        if errors:
            raise ValidationError(errors)
