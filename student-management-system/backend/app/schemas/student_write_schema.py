import re
from datetime import date

from marshmallow import Schema, ValidationError, fields, validate

NAME_PATTERN = r"^[A-Za-z][A-Za-z .'-]{0,49}$"
ROLL_PATTERN = r"^[A-Z0-9]{6,15}$"
PHONE_PATTERN = r"^[6-9][0-9]{9}$"
EMAIL_PATTERN = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"


def _validate_dob(value):
    today = date.today()
    age = today.year - value.year - ((today.month, today.day) < (value.month, value.day))
    if not 16 <= age <= 60:
        raise ValidationError("Date of birth must give an age between 16 and 60")


def _validate_admission_year(value):
    if not 2000 <= value <= date.today().year:
        raise ValidationError("Enter a valid admission year")


def _validate_phone(value):
    if value != "" and not re.fullmatch(PHONE_PATTERN, value):
        raise ValidationError("Enter a 10-digit mobile number")


class StudentWriteSchema(Schema):
    roll_number = fields.String(
        required=True,
        validate=validate.Regexp(
            ROLL_PATTERN,
            error="Roll number must be 6-15 characters (A-Z, 0-9)",
        ),
    )
    first_name = fields.String(
        required=True,
        validate=validate.Regexp(NAME_PATTERN, error="Enter a valid name"),
    )
    last_name = fields.String(
        required=True,
        validate=validate.Regexp(NAME_PATTERN, error="Enter a valid name"),
    )
    email = fields.String(
        required=True,
        validate=[
            validate.Length(max=120),
            validate.Regexp(EMAIL_PATTERN, error="Enter a valid email address"),
        ],
    )
    dob = fields.Date(
        required=True,
        validate=_validate_dob,
        error_messages={
            "invalid": "Date of birth must give an age between 16 and 60",
        },
    )
    gender = fields.String(
        required=True,
        validate=validate.OneOf(
            ["male", "female", "other"],
            error="Select a gender",
        ),
    )
    phone = fields.String(
        load_default=None,
        allow_none=True,
        validate=_validate_phone,
    )
    address = fields.String(
        load_default=None,
        allow_none=True,
        validate=validate.Length(max=255, error="Address is too long"),
    )
    department_id = fields.Integer(
        required=True,
        validate=validate.Range(min=1),
        error_messages={"required": "Select a department"},
    )
    semester = fields.Integer(
        required=True,
        validate=validate.Range(
            min=1,
            max=8,
            error="Semester must be between 1 and 8",
        ),
    )
    admission_year = fields.Integer(required=True, validate=_validate_admission_year)


class StudentUpdateSchema(Schema):
    first_name = fields.String(
        required=True,
        validate=validate.Regexp(NAME_PATTERN, error="Enter a valid name"),
    )
    last_name = fields.String(
        required=True,
        validate=validate.Regexp(NAME_PATTERN, error="Enter a valid name"),
    )
    email = fields.String(
        required=True,
        validate=[
            validate.Length(max=120),
            validate.Regexp(EMAIL_PATTERN, error="Enter a valid email address"),
        ],
    )
    dob = fields.Date(
        required=True,
        validate=_validate_dob,
        error_messages={
            "invalid": "Date of birth must give an age between 16 and 60",
        },
    )
    gender = fields.String(
        required=True,
        validate=validate.OneOf(["male", "female", "other"], error="Select a gender"),
    )
    phone = fields.String(
        load_default=None,
        allow_none=True,
        validate=_validate_phone,
    )
    address = fields.String(
        load_default=None,
        allow_none=True,
        validate=validate.Length(max=255, error="Address is too long"),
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
    admission_year = fields.Integer(required=True, validate=_validate_admission_year)


def normalize_student_fields(data):
    data["email"] = data["email"].strip().lower()
    for field in ("first_name", "last_name"):
        data[field] = re.sub(r"\s+", " ", data[field].strip())
    if data["phone"] == "":
        data["phone"] = None
    if data["address"] is not None:
        data["address"] = data["address"].strip() or None
    return data
