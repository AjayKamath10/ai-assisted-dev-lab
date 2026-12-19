from functools import wraps
import re
import secrets
import string

from flask_jwt_extended import get_jwt, verify_jwt_in_request

from app.utils.errors import ForbiddenError

PASSWORD_REGEX = re.compile(r"^(?=.*[A-Za-z])(?=.*\d).{8,}$")
PASSWORD_ERROR_MESSAGE = "Password must be 8+ characters with a letter and a number"


def validate_password_policy(password: str) -> bool:
    return bool(password and PASSWORD_REGEX.match(password))


def generate_temp_password() -> str:
    """Generate a random temporary password guaranteed to satisfy the password policy."""
    raw = secrets.token_urlsafe(8)
    letter = secrets.choice(string.ascii_letters)
    digit = secrets.choice(string.digits)
    return f"{raw}{letter}{digit}"


def role_required(*allowed_roles: str):
    """Require a valid JWT whose role claim is in allowed_roles."""

    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            claims = get_jwt()
            role = claims.get("role")
            if role not in allowed_roles:
                raise ForbiddenError("You do not have permission to perform this action")
            return fn(*args, **kwargs)

        return wrapper

    return decorator
