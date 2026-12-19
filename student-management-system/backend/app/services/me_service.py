from app.extensions import db
from app.models import Student, User
from app.utils.errors import ForbiddenError


def get_current_student(user_id):
    """Resolve the authenticated student's record without accepting a client id."""
    try:
        normalized_id = int(user_id)
    except (TypeError, ValueError) as error:
        raise ForbiddenError("A student account is required") from error
    user = db.session.get(User, normalized_id)
    if user is None or user.role != "student" or not user.is_active or user.student is None:
        raise ForbiddenError("A student account is required")
    return Student.query.filter_by(id=user.student.id).first()
