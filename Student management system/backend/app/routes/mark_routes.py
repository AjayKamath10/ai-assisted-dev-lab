from flask import Blueprint, request

from app.schemas.mark_schema import MarkBulkSaveSchema
from app.services import mark_service
from app.utils.errors import BadRequestError
from app.utils.pagination import parse_int_arg
from app.utils.responses import success
from app.utils.security import role_required

mark_bp = Blueprint("marks", __name__, url_prefix="/api/v1/marks")

_save_schema = MarkBulkSaveSchema()


@mark_bp.get("")
@role_required("admin")
def get_marks():
    course_id = parse_int_arg(request.args, "course_id", min_val=1)
    if course_id is None:
        raise BadRequestError("Query parameter 'course_id' is required")
    return success(mark_service.get_course_marks(course_id))


@mark_bp.put("")
@role_required("admin")
def save_marks():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        raise BadRequestError("Request body must be a valid JSON object")
    data = _save_schema.load(payload)
    result = mark_service.save_course_marks(
        data["course_id"],
        data["exam_type"],
        data["max_marks"],
        data["records"],
    )
    return success(result)
