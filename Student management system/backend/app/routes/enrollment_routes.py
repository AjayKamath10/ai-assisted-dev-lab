from flask import Blueprint, request

from app.schemas.course_schema import EnrollmentCreateSchema
from app.services import enrollment_service
from app.utils.errors import BadRequestError
from app.utils.responses import success
from app.utils.security import role_required

enrollment_bp = Blueprint("enrollments", __name__, url_prefix="/api/v1/enrollments")

_create_schema = EnrollmentCreateSchema()


@enrollment_bp.post("")
@role_required("admin")
def enroll_student():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        raise BadRequestError("Request body must be a valid JSON object")
    data = _create_schema.load(payload)
    result = enrollment_service.enroll_student(data["student_id"], data["course_id"])
    return success(result, status_code=201)


@enrollment_bp.delete("/<int:enrollment_id>")
@role_required("admin")
def unenroll_student(enrollment_id: int):
    return success(enrollment_service.unenroll_student(enrollment_id))
