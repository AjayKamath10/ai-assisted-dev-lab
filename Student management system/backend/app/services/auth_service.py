from flask import current_app
from flask_jwt_extended import create_access_token
from sqlalchemy.orm import joinedload
from werkzeug.security import check_password_hash, generate_password_hash

from app.extensions import db
from app.models.user import User
from app.utils.errors import UnauthenticatedError, ValidationFailed


def login(email: str, password: str) -> dict:
    """Authenticate a user by email and password and return a JWT + user summary.

    Raises:
        UnauthenticatedError: If email does not exist, password is wrong, or user is inactive.
    """
    normalized_email = email.strip().lower()
    user = User.query.filter_by(email=normalized_email).first()
    if (
        user is None
        or not user.is_active
        or not check_password_hash(user.password_hash, password)
    ):
        current_app.logger.warning("Failed login attempt for email=%s", normalized_email)
        raise UnauthenticatedError("Invalid email or password")

    access_token = create_access_token(
        identity=str(user.id),
        additional_claims={"role": user.role},
    )
    return {
        "access_token": access_token,
        "user": {
            "id": user.id,
            "email": user.email,
            "role": user.role,
            "name": user.display_name,
        },
    }


def get_current_user(user_id: int) -> dict:
    """Return the authenticated user's profile info, including student_id if applicable.

    Raises:
        UnauthenticatedError: If the user does not exist or is inactive.
    """
    user = (
        User.query.options(joinedload(User.student))
        .filter_by(id=user_id)
        .first()
    )
    if user is None or not user.is_active:
        raise UnauthenticatedError("Session expired, please log in again")

    return {
        "id": user.id,
        "email": user.email,
        "role": user.role,
        "name": user.display_name,
        "student_id": user.student.id if user.student else None,
    }


def change_password(user_id: int, current_password: str, new_password: str) -> dict:
    """Update the authenticated user's password after verifying current_password.

    Raises:
        UnauthenticatedError: If the user does not exist or is inactive.
        ValidationFailed: If current_password does not match.
    """
    user = db.session.get(User, user_id)
    if user is None or not user.is_active:
        raise UnauthenticatedError("Session expired, please log in again")

    if not check_password_hash(user.password_hash, current_password):
        raise ValidationFailed(
            "Current password is incorrect",
            details={"current_password": "Current password is incorrect"},
        )

    user.password_hash = generate_password_hash(new_password)
    db.session.commit()
    return {"message": "Password updated"}
