from marshmallow import Schema, ValidationError, fields, validate, validates_schema

EXAM_TYPES = ["internal_1", "internal_2", "assignment", "final"]


class MarksQuerySchema(Schema):
    course_id = fields.Integer(required=True, validate=validate.Range(min=1))


class MarkRecordSchema(Schema):
    student_id = fields.Integer(required=True, validate=validate.Range(min=1))
    obtained_marks = fields.Float(required=True)


class MarksSaveSchema(Schema):
    course_id = fields.Integer(required=True, validate=validate.Range(min=1))
    exam_type = fields.String(required=True, validate=validate.OneOf(EXAM_TYPES))
    max_marks = fields.Integer(
        required=True,
        validate=validate.Range(min=1, max=100, error="Max marks must be 1-100"),
    )
    records = fields.List(
        fields.Nested(MarkRecordSchema),
        required=True,
    )

    @validates_schema
    def validate_mark_ranges(self, data, **_kwargs):
        maximum = data.get("max_marks")
        errors = {}
        for index, record in enumerate(data.get("records", [])):
            obtained = record["obtained_marks"]
            if maximum is not None and (obtained < 0 or obtained > maximum):
                errors[index] = {
                    "obtained_marks": f"Marks must be between 0 and {maximum}"
                }
        if errors:
            raise ValidationError({"records": errors})

