from flask import Blueprint, request

from app.schemas.student_schema import StudentCreateSchema, StudentUpdateSchema
from app.services import attendance_service, mark_service, student_service
from app.utils.errors import BadRequestError
from app.utils.pagination import parse_int_arg, parse_pagination_args
from app.utils.responses import paginated, success
from app.utils.security import role_required

student_bp = Blueprint("students", __name__, url_prefix="/api/v1/students")

_create_schema = StudentCreateSchema()
_update_schema = StudentUpdateSchema()


def _get_json_body() -> dict:
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        raise BadRequestError("Request body must be a valid JSON object")
    return payload


@student_bp.get("")
@role_required("admin")
def list_students():
    page, per_page = parse_pagination_args(request.args)
    department_id = parse_int_arg(request.args, "department_id", min_val=1)
    semester = parse_int_arg(request.args, "semester", min_val=1, max_val=8)
    q = request.args.get("q") or None
    status = request.args.get("status") or None
    sort = request.args.get("sort") or "name"

    items, meta = student_service.list_students(
        q=q,
        department_id=department_id,
        semester=semester,
        status=status,
        sort=sort,
        page=page,
        per_page=per_page,
    )
    return paginated(items, meta)


@student_bp.post("")
@role_required("admin")
def create_student():
    data = _create_schema.load(_get_json_body())
    result = student_service.create_student(data)
    return success(result, status_code=201)


@student_bp.get("/<int:student_id>")
@role_required("admin")
def get_student(student_id: int):
    return success(student_service.get_student(student_id))


@student_bp.put("/<int:student_id>")
@role_required("admin")
def update_student(student_id: int):
    data = _update_schema.load(_get_json_body())
    return success(student_service.update_student(student_id, data))


@student_bp.delete("/<int:student_id>")
@role_required("admin")
def deactivate_student(student_id: int):
    return success(student_service.deactivate_student(student_id))


@student_bp.post("/<int:student_id>/reactivate")
@role_required("admin")
def reactivate_student(student_id: int):
    return success(student_service.reactivate_student(student_id))


@student_bp.get("/<int:student_id>/courses")
@role_required("admin")
def get_student_courses(student_id: int):
    return success(student_service.get_student_courses(student_id))


@student_bp.get("/<int:student_id>/attendance-summary")
@role_required("admin")
def get_student_attendance_summary(student_id: int):
    return success(attendance_service.get_student_attendance_summary(student_id))


@student_bp.get("/<int:student_id>/marks")
@role_required("admin")
def get_student_marks(student_id: int):
    return success(mark_service.get_student_marks(student_id))
