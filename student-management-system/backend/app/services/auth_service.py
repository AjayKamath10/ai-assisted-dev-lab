from flask import current_app
from werkzeug.security import check_password_hash, generate_password_hash

from app.extensions import db
from app.models import User
from app.utils.errors import UnauthorizedError, ValidationFailed


def authenticate(email, password):
    """Return an active user for valid credentials; otherwise raise 401."""
    normalized_email = email.strip().lower()
    user = User.query.filter_by(email=normalized_email).first()
    if user is None or not user.is_active or not check_password_hash(
        user.password_hash,
        password,
    ):
        current_app.logger.warning("Login failed")
        raise UnauthorizedError("Invalid email or password")
    return user


def get_active_user(user_id):
    """Return the active user identified by a signed access token; otherwise raise 401."""
    try:
        normalized_id = int(user_id)
    except (TypeError, ValueError) as error:
        raise UnauthorizedError("Invalid or inactive account") from error

    user = db.session.get(User, normalized_id)
    if user is None or not user.is_active:
        raise UnauthorizedError("Invalid or inactive account")
    return user


def change_password(user, current_password, new_password):
    """Change an active user's password; raise 422 for an incorrect current password."""
    if not check_password_hash(user.password_hash, current_password):
        raise ValidationFailed(
            "Please fix the highlighted fields",
            details={"current_password": "Current password is incorrect"},
        )

    user.password_hash = generate_password_hash(new_password)
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
