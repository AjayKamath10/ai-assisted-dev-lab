from flask import current_app
from sqlalchemy import func
from werkzeug.security import check_password_hash

from app.extensions import db
from app.models.user import User


def authenticate_user(email, password):
    """Return an active matching user, or None when credentials cannot be verified."""
    user = db.session.scalar(
        db.select(User).where(func.lower(User.email) == email.casefold())
    )
    if user is None or not user.is_active:
        current_app.logger.warning("Login rejected.")
        return None
    if not check_password_hash(user.password_hash, password):
        current_app.logger.warning("Login rejected.")
        return None
    return user
