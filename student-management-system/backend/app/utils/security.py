import re
from functools import wraps

from flask import jsonify
from flask_jwt_extended import get_jwt
from marshmallow import ValidationError

from app.utils.errors import ForbiddenError

PASSWORD_POLICY_MESSAGE = "Password must be 8+ characters with a letter and a number"


def role_required(role):
    def decorator(function):
        @wraps(function)
        def wrapped(*args, **kwargs):
            if get_jwt().get("role") != role:
                raise ForbiddenError("You do not have permission to access this resource")
            return function(*args, **kwargs)

        return wrapped

    return decorator


def validate_password(value):
    if len(value) < 8 or not re.search(r"[A-Za-z]", value) or not re.search(r"\d", value):
        raise ValidationError(PASSWORD_POLICY_MESSAGE)
    return value


def register_jwt_error_handlers(jwt_manager):
    @jwt_manager.unauthorized_loader
    def handle_missing_token(_reason):
        return _unauthenticated("Authentication is required")

    @jwt_manager.invalid_token_loader
    def handle_invalid_token(_reason):
        return _unauthenticated("Invalid or expired token")

    @jwt_manager.expired_token_loader
    def handle_expired_token(_header, _payload):
        return _unauthenticated("Session expired, please log in again")


def _unauthenticated(message):
    return (
        jsonify(
            {
                "error": {
                    "code": "UNAUTHENTICATED",
                    "message": message,
                }
            }
        ),
        401,
    )
