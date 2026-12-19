from flask import Blueprint
from flask_jwt_extended import get_jwt_identity

from app.services import attendance_service, mark_service, student_service
from app.utils.responses import success
from app.utils.security import role_required

me_bp = Blueprint("me", __name__, url_prefix="/api/v1/me")


@me_bp.get("/profile")
@role_required("student")
def get_profile():
    student = student_service.get_student_by_user_id(int(get_jwt_identity()))
    return success(student_service.serialize_student(student))


@me_bp.get("/courses")
@role_required("student")
def get_courses():
    student = student_service.get_student_by_user_id(int(get_jwt_identity()))
    return success(student_service.get_student_courses(student.id))


@me_bp.get("/attendance")
@role_required("student")
def get_attendance():
    student = student_service.get_student_by_user_id(int(get_jwt_identity()))
    return success(attendance_service.get_student_attendance_summary(student.id))


@me_bp.get("/marks")
@role_required("student")
def get_marks():
    student = student_service.get_student_by_user_id(int(get_jwt_identity()))
    return success(mark_service.get_student_marks(student.id))
