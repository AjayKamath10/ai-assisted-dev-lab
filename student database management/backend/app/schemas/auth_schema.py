from marshmallow import RAISE, Schema, fields, pre_load, validate


class LoginSchema(Schema):
    email = fields.Email(
        required=True,
        validate=validate.Length(max=120),
        error_messages={
            "invalid": "Enter a valid email address",
            "required": "Enter a valid email address",
        },
    )
    password = fields.String(
        required=True,
        validate=validate.Length(min=1),
        error_messages={"required": "Password is required"},
    )

    class Meta:
        unknown = RAISE

    @pre_load
    def normalize_email(self, data, **kwargs):
        if isinstance(data, dict) and isinstance(data.get("email"), str):
            data = dict(data)
            data["email"] = data["email"].strip().casefold()
        return data
