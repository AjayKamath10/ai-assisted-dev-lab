from flask import Blueprint, request

from app.schemas.course_schema import CourseCreateSchema, CourseUpdateSchema
from app.services import course_service
from app.utils.errors import BadRequestError
from app.utils.pagination import parse_int_arg, parse_pagination_args
from app.utils.responses import paginated, success
from app.utils.security import role_required

course_bp = Blueprint("courses", __name__, url_prefix="/api/v1/courses")

_create_schema = CourseCreateSchema()
_update_schema = CourseUpdateSchema()


def _get_json_body() -> dict:
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        raise BadRequestError("Request body must be a valid JSON object")
    return payload


@course_bp.get("")
@role_required("admin")
def list_courses():
    page, per_page = parse_pagination_args(request.args)
    department_id = parse_int_arg(request.args, "department_id", min_val=1)
    semester = parse_int_arg(request.args, "semester", min_val=1, max_val=8)
    q = request.args.get("q") or None

    items, meta = course_service.list_courses(
        q=q,
        department_id=department_id,
        semester=semester,
        page=page,
        per_page=per_page,
    )
    return paginated(items, meta)


@course_bp.post("")
@role_required("admin")
def create_course():
    data = _create_schema.load(_get_json_body())
    return success(course_service.create_course(data), status_code=201)


@course_bp.get("/<int:course_id>")
@role_required("admin")
def get_course(course_id: int):
    return success(course_service.get_course(course_id))


@course_bp.put("/<int:course_id>")
@role_required("admin")
def update_course(course_id: int):
    data = _update_schema.load(_get_json_body())
    return success(course_service.update_course(course_id, data))


@course_bp.delete("/<int:course_id>")
@role_required("admin")
def delete_course(course_id: int):
    return success(course_service.delete_course(course_id))


@course_bp.get("/<int:course_id>/students")
@role_required("admin")
def get_course_students(course_id: int):
    return success(course_service.get_course_students(course_id))
