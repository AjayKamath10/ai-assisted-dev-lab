from datetime import date

from flask import Blueprint, request

from app.schemas.attendance_schema import AttendanceBulkSaveSchema
from app.services import attendance_service
from app.utils.errors import BadRequestError
from app.utils.pagination import parse_int_arg
from app.utils.responses import success
from app.utils.security import role_required

attendance_bp = Blueprint("attendance", __name__, url_prefix="/api/v1/attendance")

_save_schema = AttendanceBulkSaveSchema()


@attendance_bp.get("")
@role_required("admin")
def get_attendance():
    course_id = parse_int_arg(request.args, "course_id", min_val=1)
    if course_id is None:
        raise BadRequestError("Query parameter 'course_id' is required")

    raw_date = request.args.get("date")
    if not raw_date:
        raise BadRequestError("Query parameter 'date' is required")
    try:
        target_date = date.fromisoformat(raw_date)
    except ValueError as exc:
        raise BadRequestError("Query parameter 'date' must be in YYYY-MM-DD format") from exc

    return success(attendance_service.get_course_attendance(course_id, target_date))


@attendance_bp.put("")
@role_required("admin")
def save_attendance():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        raise BadRequestError("Request body must be a valid JSON object")
    data = _save_schema.load(payload)
    result = attendance_service.save_course_attendance(
        data["course_id"], data["date"], data["records"]
    )
    return success(result)
