from sqlalchemy import or_
from sqlalchemy.orm import joinedload, selectinload

from app.extensions import db
from app.models import Course, Department, Enrollment, Student
from app.utils.errors import ConflictError, NotFoundError, ValidationFailed


def list_courses(filters):
    """Return a paginated, filtered course list."""
    query = Course.query.options(
        joinedload(Course.department),
        selectinload(Course.enrollments),
    )
    search = filters["q"].strip()
    if search:
        term = f"%{search}%"
        query = query.filter(or_(Course.code.ilike(term), Course.title.ilike(term)))
    if filters["department_id"] is not None:
        query = query.filter(Course.department_id == filters["department_id"])
    if filters["semester"] is not None:
        query = query.filter(Course.semester == filters["semester"])
    page = query.order_by(Course.code).paginate(
        page=filters["page"],
        per_page=filters["per_page"],
        error_out=False,
    )
    return page.items, page.total, page.pages


def get_course(course_id):
    """Return course details and department, or raise 404."""
    course = (
        Course.query.options(
            joinedload(Course.department),
            selectinload(Course.enrollments),
        )
        .filter_by(id=course_id)
        .first()
    )
    if course is None:
        raise NotFoundError("Course not found")
    return course


def create_course(values):
    """Create a course after checking unique code and valid department."""
    data = dict(values)
    data["code"] = data["code"].upper()
    if Course.query.filter_by(code=data["code"]).first():
        raise ConflictError(
            "Course code already exists",
            details={"code": "Course code already exists"},
        )
    department = db.session.get(Department, data["department_id"])
    if department is None:
        raise ValidationFailed(
            "Please fix the highlighted fields",
            details={"department_id": "Select a department"},
        )
    course = Course(
        code=data["code"],
        title=data["title"].strip(),
        credits=data["credits"],
        department=department,
        semester=data["semester"],
        description=data["description"].strip() if data["description"] else None,
    )
    db.session.add(course)
    _commit()
    return get_course(course.id)


def update_course(course_id, values):
    """Update course details while keeping the course code immutable."""
    course = get_course(course_id)
    data = dict(values)
    department = db.session.get(Department, data["department_id"])
    if department is None:
        raise ValidationFailed(
            "Please fix the highlighted fields",
            details={"department_id": "Select a department"},
        )
    course.title = data["title"].strip()
    course.credits = data["credits"]
    course.department = department
    course.semester = data["semester"]
    course.description = data["description"].strip() if data["description"] else None
    _commit()
    return get_course(course_id)


def delete_course(course_id):
    """Delete an empty course; reject deletion while enrollments exist."""
    course = get_course(course_id)
    if course.enrollments:
        raise ConflictError("Cannot delete a course that has enrolled students")
    db.session.delete(course)
    _commit()


def get_course_students(course_id):
    """Return enrolled students and enrollment ids for a course."""
    course = get_course(course_id)
    enrollments = (
        Enrollment.query.join(Enrollment.student)
        .options(
            joinedload(Enrollment.student).joinedload(Student.user),
        )
        .filter(Enrollment.course_id == course.id)
        .order_by(Student.roll_number)
        .all()
    )
    return [
        {
            "enrollment_id": enrollment.id,
            "student": {
                "id": enrollment.student.id,
                "roll_number": enrollment.student.roll_number,
                "first_name": enrollment.student.first_name,
                "last_name": enrollment.student.last_name,
            },
        }
        for enrollment in enrollments
    ]


def _commit():
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
