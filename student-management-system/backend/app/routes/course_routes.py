from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from marshmallow import ValidationError

from app.schemas.course_schema import (
    CourseCreateSchema,
    CourseReadSchema,
    CourseUpdateSchema,
    CoursesQuerySchema,
)
from app.services.course_service import (
    create_course,
    delete_course,
    get_course,
    get_course_students,
    list_courses,
    update_course,
)
from app.utils.errors import BadRequestError
from app.utils.responses import paginated, success
from app.utils.security import role_required

course_bp = Blueprint("courses", __name__)
course_schema = CourseReadSchema()
course_list_schema = CourseReadSchema(many=True)
course_create_schema = CourseCreateSchema()
course_update_schema = CourseUpdateSchema()
courses_query_schema = CoursesQuerySchema()


@course_bp.get("")
@jwt_required()
@role_required("admin")
def get_courses():
    filters = _load_query()
    courses, total, pages = list_courses(filters)
    return jsonify(
        paginated(
            course_list_schema.dump(courses),
            filters["page"],
            filters["per_page"],
            total,
            pages,
        )
    )


@course_bp.post("")
@jwt_required()
@role_required("admin")
def create_course_record():
    values = course_create_schema.load(request.get_json())
    return jsonify(success(course_schema.dump(create_course(values)))), 201


@course_bp.get("/<int:course_id>")
@jwt_required()
@role_required("admin")
def get_course_detail(course_id):
    return jsonify(success(course_schema.dump(get_course(course_id))))


@course_bp.put("/<int:course_id>")
@jwt_required()
@role_required("admin")
def update_course_record(course_id):
    values = course_update_schema.load(request.get_json())
    return jsonify(success(course_schema.dump(update_course(course_id, values))))


@course_bp.delete("/<int:course_id>")
@jwt_required()
@role_required("admin")
def delete_course_record(course_id):
    delete_course(course_id)
    return jsonify(success({"id": course_id, "message": "Course deleted"}))


@course_bp.get("/<int:course_id>/students")
@jwt_required()
@role_required("admin")
def get_enrolled_students(course_id):
    return jsonify(success(get_course_students(course_id)))


def _load_query():
    try:
        return courses_query_schema.load(request.args)
    except ValidationError as error:
        raise BadRequestError("Invalid query parameters") from error
