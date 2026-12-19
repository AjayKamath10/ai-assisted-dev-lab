from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from marshmallow import ValidationError

from app.schemas.mark_schema import MarksQuerySchema, MarksSaveSchema
from app.services.mark_service import get_course_marks, save_course_marks
from app.utils.errors import BadRequestError, ValidationFailed
from app.utils.responses import success
from app.utils.security import role_required

mark_bp = Blueprint("marks", __name__)
marks_query_schema = MarksQuerySchema()
marks_save_schema = MarksSaveSchema()


@mark_bp.get("")
@jwt_required()
@role_required("admin")
def get_marks():
    try:
        values = marks_query_schema.load(request.args)
    except ValidationError as error:
        raise BadRequestError("Invalid marks query") from error
    return jsonify(success(get_course_marks(**values)))


@mark_bp.put("")
@jwt_required()
@role_required("admin")
def put_marks():
    values = marks_save_schema.load(request.get_json())
    return jsonify(success(save_course_marks(**values)))
