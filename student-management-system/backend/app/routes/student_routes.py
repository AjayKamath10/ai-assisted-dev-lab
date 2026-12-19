from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from marshmallow import ValidationError

from app.schemas.student_schema import StudentReadSchema, StudentsQuerySchema
from app.schemas.student_write_schema import (
    StudentUpdateSchema,
    StudentWriteSchema,
    normalize_student_fields,
)
from app.services.student_service import (
    get_attendance_summary,
    get_student,
    get_student_courses,
    get_student_marks,
    list_students,
    create_student,
    deactivate_student,
    reactivate_student,
    update_student,
)
from app.utils.errors import BadRequestError
from app.utils.responses import paginated, success
from app.utils.security import role_required

student_bp = Blueprint("students", __name__)
student_schema = StudentReadSchema()
student_list_schema = StudentReadSchema(many=True)
students_query_schema = StudentsQuerySchema()
student_create_schema = StudentWriteSchema()
student_update_schema = StudentUpdateSchema()


@student_bp.post("")
@jwt_required()
@role_required("admin")
def create_student_record():
    values = normalize_student_fields(student_create_schema.load(request.get_json()))
    student, temporary_password = create_student(values)
    data = student_schema.dump(student)
    data["temp_password"] = temporary_password
    return jsonify(success(data)), 201


@student_bp.get("")
@jwt_required()
@role_required("admin")
def get_students():
    filters = _load_query()
    students, total, pages = list_students(filters)
    return jsonify(
        paginated(
            student_list_schema.dump(students),
            filters["page"],
            filters["per_page"],
            total,
            pages,
        )
    )


@student_bp.get("/<int:student_id>")
@jwt_required()
@role_required("admin")
def get_student_detail(student_id):
    return jsonify(success(student_schema.dump(get_student(student_id))))


@student_bp.put("/<int:student_id>")
@jwt_required()
@role_required("admin")
def update_student_record(student_id):
    values = normalize_student_fields(student_update_schema.load(request.get_json()))
    student = update_student(student_id, values)
    return jsonify(success(student_schema.dump(student)))


@student_bp.delete("/<int:student_id>")
@jwt_required()
@role_required("admin")
def deactivate_student_record(student_id):
    return jsonify(success(deactivate_student(student_id)))


@student_bp.post("/<int:student_id>/reactivate")
@jwt_required()
@role_required("admin")
def reactivate_student_record(student_id):
    return jsonify(success(reactivate_student(student_id)))


@student_bp.get("/<int:student_id>/courses")
@jwt_required()
@role_required("admin")
def get_courses(student_id):
    return jsonify(success(get_student_courses(student_id)))


@student_bp.get("/<int:student_id>/attendance-summary")
@jwt_required()
@role_required("admin")
def get_attendance(student_id):
    return jsonify(success(get_attendance_summary(student_id)))


@student_bp.get("/<int:student_id>/marks")
@jwt_required()
@role_required("admin")
def get_marks(student_id):
    return jsonify(success(get_student_marks(student_id)))


def _load_query():
    try:
        return students_query_schema.load(request.args)
    except ValidationError as error:
        raise BadRequestError("Invalid query parameters") from error
