from datetime import timezone

from marshmallow import Schema, fields, validate


class StudentsQuerySchema(Schema):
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
    status = fields.String(
        load_default=None,
        allow_none=True,
        validate=validate.OneOf(["active", "inactive"]),
    )
    page = fields.Integer(load_default=1, validate=validate.Range(min=1))
    per_page = fields.Integer(
        load_default=10,
        validate=validate.Range(min=1, max=50),
    )


class DepartmentReadSchema(Schema):
    id = fields.Integer()
    code = fields.String()
    name = fields.String()


class StudentReadSchema(Schema):
    id = fields.Integer()
    roll_number = fields.String()
    first_name = fields.String()
    last_name = fields.String()
    email = fields.String(attribute="user.email")
    dob = fields.Date(format="%Y-%m-%d")
    gender = fields.String()
    phone = fields.String(allow_none=True)
    address = fields.String(allow_none=True)
    department = fields.Nested(DepartmentReadSchema)
    semester = fields.Integer()
    admission_year = fields.Integer()
    status = fields.String()
    created_at = fields.Method("serialize_created_at")

    @staticmethod
    def serialize_created_at(student):
        created_at = student.created_at
        if created_at.tzinfo is None:
            created_at = created_at.replace(tzinfo=timezone.utc)
        return created_at.isoformat().replace("+00:00", "Z")
