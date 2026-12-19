from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from marshmallow import ValidationError

from app.schemas.attendance_schema import AttendanceQuerySchema, AttendanceSaveSchema
from app.services.attendance_service import get_roster, save_attendance
from app.utils.errors import BadRequestError
from app.utils.responses import success
from app.utils.security import role_required

attendance_bp = Blueprint("attendance", __name__)
attendance_query_schema = AttendanceQuerySchema()
attendance_save_schema = AttendanceSaveSchema()


@attendance_bp.get("")
@jwt_required()
@role_required("admin")
def get_attendance_roster():
    try:
        values = attendance_query_schema.load(request.args)
    except ValidationError as error:
        raise BadRequestError("Invalid attendance query") from error
    return jsonify(success(get_roster(**values)))


@attendance_bp.put("")
@jwt_required()
@role_required("admin")
def put_attendance():
    values = attendance_save_schema.load(request.get_json())
    return jsonify(success(save_attendance(**values)))
