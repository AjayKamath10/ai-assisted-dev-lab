from marshmallow import EXCLUDE, Schema, ValidationError, fields, pre_load, validate, validates

from app.utils.security import PASSWORD_ERROR_MESSAGE, validate_password_policy


class LoginSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    email = fields.Email(
        required=True,
        validate=validate.Length(max=120, error="Enter a valid email address"),
        error_messages={
            "required": "Enter a valid email address",
            "invalid": "Enter a valid email address",
            "null": "Enter a valid email address",
        },
    )
    password = fields.String(
        required=True,
        validate=validate.Length(min=1, error="Password is required"),
        error_messages={
            "required": "Password is required",
            "null": "Password is required",
        },
    )

    @pre_load
    def normalize_input(self, data, **_kwargs):
        if isinstance(data, dict) and isinstance(data.get("email"), str):
            data = dict(data)
            data["email"] = data["email"].strip().lower()
        return data


class ChangePasswordSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    current_password = fields.String(
        required=True,
        validate=validate.Length(min=1, error="Current password is required"),
        error_messages={
            "required": "Current password is required",
            "null": "Current password is required",
        },
    )
    new_password = fields.String(
        required=True,
        error_messages={
            "required": PASSWORD_ERROR_MESSAGE,
            "null": PASSWORD_ERROR_MESSAGE,
        },
    )

    @validates("new_password")
    def validate_new_password(self, value: str, **_kwargs):
        if not validate_password_policy(value):
            raise ValidationError(PASSWORD_ERROR_MESSAGE)
