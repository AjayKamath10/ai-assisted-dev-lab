from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required

from app.schemas.enrollment_schema import EnrollmentCreateSchema
from app.services.enrollment_service import create_enrollment, delete_enrollment
from app.utils.responses import success
from app.utils.security import role_required

enrollment_bp = Blueprint("enrollments", __name__)
enrollment_schema = EnrollmentCreateSchema()


@enrollment_bp.post("")
@jwt_required()
@role_required("admin")
def enroll_student():
    values = enrollment_schema.load(request.get_json())
    return jsonify(success(create_enrollment(**values))), 201


@enrollment_bp.delete("/<int:enrollment_id>")
@jwt_required()
@role_required("admin")
def unenroll_student(enrollment_id):
    delete_enrollment(enrollment_id)
    return jsonify(success({"id": enrollment_id, "message": "Student unenrolled"}))
