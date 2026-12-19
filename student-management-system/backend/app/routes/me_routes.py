from flask import Blueprint, jsonify
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.schemas.student_schema import StudentReadSchema
from app.services.me_service import get_current_student
from app.services.student_service import (
    get_attendance_summary,
    get_student_courses,
    get_student_marks,
)
from app.utils.responses import success
from app.utils.security import role_required

me_bp = Blueprint("me", __name__)
student_schema = StudentReadSchema()


@me_bp.get("/profile")
@jwt_required()
@role_required("student")
def get_my_profile():
    student = get_current_student(get_jwt_identity())
    return jsonify(success(student_schema.dump(student)))


@me_bp.get("/courses")
@jwt_required()
@role_required("student")
def get_my_courses():
    student = get_current_student(get_jwt_identity())
    return jsonify(success(get_student_courses(student.id)))


@me_bp.get("/attendance")
@jwt_required()
@role_required("student")
def get_my_attendance():
    student = get_current_student(get_jwt_identity())
    return jsonify(success(get_attendance_summary(student.id)))


@me_bp.get("/marks")
@jwt_required()
@role_required("student")
def get_my_marks():
    student = get_current_student(get_jwt_identity())
    return jsonify(success(get_student_marks(student.id)))
