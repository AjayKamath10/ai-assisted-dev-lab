from datetime import date
import re

from marshmallow import EXCLUDE, Schema, ValidationError, fields, pre_load, validate, validates

NAME_REGEX = re.compile(r"^[A-Za-z .'-]{1,50}$")
ROLL_REGEX = re.compile(r"^[A-Z0-9]{6,15}$")
PHONE_REGEX = re.compile(r"^[6-9]\d{9}$")


def _validate_name(value: str) -> None:
    if not value or not value.strip() or not NAME_REGEX.match(value):
        raise ValidationError("Enter a valid name")


def _validate_dob(value: date) -> None:
    today = date.today()
    age = today.year - value.year - ((today.month, today.day) < (value.month, value.day))
    if age < 16 or age > 60:
        raise ValidationError("Date of birth must give an age between 16 and 60")


def _validate_phone(value: str | None) -> None:
    if value is None or value == "":
        return
    if not PHONE_REGEX.match(value):
        raise ValidationError("Enter a 10-digit mobile number")


def _validate_admission_year(value: int) -> None:
    current_year = date.today().year
    if value < 2000 or value > current_year:
        raise ValidationError("Enter a valid admission year")


class StudentBaseSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    first_name = fields.String(
        required=True,
        error_messages={"required": "Enter a valid name", "null": "Enter a valid name"},
    )
    last_name = fields.String(
        required=True,
        error_messages={"required": "Enter a valid name", "null": "Enter a valid name"},
    )
    email = fields.Email(
        required=True,
        validate=validate.Length(max=120, error="Enter a valid email address"),
        error_messages={
            "required": "Enter a valid email address",
            "invalid": "Enter a valid email address",
            "null": "Enter a valid email address",
        },
    )
    dob = fields.Date(
        required=True,
        format="%Y-%m-%d",
        error_messages={
            "required": "Date of birth must give an age between 16 and 60",
            "invalid": "Date of birth must give an age between 16 and 60",
            "null": "Date of birth must give an age between 16 and 60",
        },
    )
    gender = fields.String(
        required=True,
        validate=validate.OneOf(
            ["male", "female", "other"], error="Select a gender"
        ),
        error_messages={"required": "Select a gender", "null": "Select a gender"},
    )
    phone = fields.String(allow_none=True, load_default=None)
    address = fields.String(
        allow_none=True,
        load_default=None,
        validate=validate.Length(max=255, error="Address is too long"),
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
    admission_year = fields.Integer(
        required=True,
        strict=False,
        error_messages={
            "required": "Enter a valid admission year",
            "invalid": "Enter a valid admission year",
            "null": "Enter a valid admission year",
        },
    )

    @pre_load
    def normalize_fields(self, data, **_kwargs):
        if not isinstance(data, dict):
            return data
        cleaned = dict(data)
        for key in ("first_name", "last_name", "address"):
            if isinstance(cleaned.get(key), str):
                cleaned[key] = cleaned[key].strip()
        if isinstance(cleaned.get("email"), str):
            cleaned["email"] = cleaned["email"].strip().lower()
        if isinstance(cleaned.get("gender"), str):
            cleaned["gender"] = cleaned["gender"].strip().lower()
        if isinstance(cleaned.get("phone"), str):
            stripped = cleaned["phone"].strip()
            cleaned["phone"] = stripped if stripped else None
        if cleaned.get("address") == "":
            cleaned["address"] = None
        return cleaned

    @validates("first_name")
    def check_first_name(self, value: str, **_kwargs):
        _validate_name(value)

    @validates("last_name")
    def check_last_name(self, value: str, **_kwargs):
        _validate_name(value)

    @validates("dob")
    def check_dob(self, value: date, **_kwargs):
        _validate_dob(value)

    @validates("phone")
    def check_phone(self, value: str | None, **_kwargs):
        _validate_phone(value)

    @validates("admission_year")
    def check_admission_year(self, value: int, **_kwargs):
        _validate_admission_year(value)


class StudentCreateSchema(StudentBaseSchema):
    roll_number = fields.String(
        required=True,
        error_messages={
            "required": "Roll number must be 6-15 characters (A-Z, 0-9)",
            "null": "Roll number must be 6-15 characters (A-Z, 0-9)",
        },
    )

    @pre_load
    def normalize_roll_number(self, data, **_kwargs):
        if isinstance(data, dict) and isinstance(data.get("roll_number"), str):
            data = dict(data)
            data["roll_number"] = data["roll_number"].strip().upper()
        return data

    @validates("roll_number")
    def check_roll_number(self, value: str, **_kwargs):
        if not ROLL_REGEX.match(value):
            raise ValidationError("Roll number must be 6-15 characters (A-Z, 0-9)")


class StudentUpdateSchema(StudentBaseSchema):
    pass
