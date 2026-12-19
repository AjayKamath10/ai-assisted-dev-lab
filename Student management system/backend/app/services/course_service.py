from sqlalchemy import func, or_
from sqlalchemy.orm import joinedload

from app.extensions import db
from app.models.course import Course
from app.models.department import Department
from app.models.enrollment import Enrollment
from app.models.student import Student
from app.utils.errors import ConflictError, NotFoundError, ValidationFailed
from app.utils.pagination import paginate


def serialize_course(course: Course, enrollment_count: int = 0) -> dict:
    """Serialize a Course model with department and enrollment_count."""
    return {
        "id": course.id,
        "code": course.code,
        "title": course.title,
        "credits": course.credits,
        "semester": course.semester,
        "description": course.description,
        "department": {
            "id": course.department.id,
            "code": course.department.code,
            "name": course.department.name,
        },
        "enrollment_count": enrollment_count,
    }


def list_departments() -> list[dict]:
    """Return all departments ordered by id."""
    departments = Department.query.order_by(Department.id.asc()).all()
    return [
        {"id": d.id, "code": d.code, "name": d.name}
        for d in departments
    ]


def list_courses(
    q: str | None = None,
    department_id: int | None = None,
    semester: int | None = None,
    page: int = 1,
    per_page: int = 10,
) -> tuple[list[dict], dict]:
    """List courses with search, department/semester filters, and pagination."""
    query = Course.query.options(joinedload(Course.department))

    if q:
        pattern = f"%{q.strip()}%"
        query = query.filter(
            or_(Course.code.ilike(pattern), Course.title.ilike(pattern))
        )
    if department_id is not None:
        query = query.filter(Course.department_id == department_id)
    if semester is not None:
        query = query.filter(Course.semester == semester)

    query = query.order_by(Course.code.asc())
    courses, meta = paginate(query, page, per_page)

    course_ids = [c.id for c in courses]
    counts: dict[int, int] = {}
    if course_ids:
        rows = (
            db.session.query(Enrollment.course_id, func.count(Enrollment.id))
            .filter(Enrollment.course_id.in_(course_ids))
            .group_by(Enrollment.course_id)
            .all()
        )
        counts = {cid: cnt for cid, cnt in rows}

    return [serialize_course(c, counts.get(c.id, 0)) for c in courses], meta


def get_course_model(course_id: int) -> Course:
    """Fetch a Course ORM object by id or raise NotFoundError."""
    course = (
        Course.query.options(joinedload(Course.department))
        .filter_by(id=course_id)
        .first()
    )
    if course is None:
        raise NotFoundError("Course not found")
    return course


def get_course(course_id: int) -> dict:
    """Return a single course with enrollment_count.

    Raises:
        NotFoundError: If the course does not exist.
    """
    course = get_course_model(course_id)
    enrollment_count = Enrollment.query.filter_by(course_id=course.id).count()
    return serialize_course(course, enrollment_count)


def create_course(data: dict) -> dict:
    """Create a new course.

    Raises:
        ValidationFailed: If department_id does not exist.
        ConflictError: If course code already exists.
    """
    department = db.session.get(Department, data["department_id"])
    if department is None:
        raise ValidationFailed(
            "Select a department",
            details={"department_id": "Select a department"},
        )

    if Course.query.filter_by(code=data["code"]).first():
        raise ConflictError(
            "Course code already exists",
            details={"code": "Course code already exists"},
        )

    course = Course(
        code=data["code"],
        title=data["title"],
        credits=data["credits"],
        semester=data["semester"],
        description=data.get("description"),
        department_id=department.id,
    )
    db.session.add(course)
    db.session.commit()
    return serialize_course(get_course_model(course.id), 0)


def update_course(course_id: int, data: dict) -> dict:
    """Update an existing course (code is never changed).

    Raises:
        NotFoundError: If the course does not exist.
        ValidationFailed: If department_id does not exist.
    """
    course = get_course_model(course_id)
    department = db.session.get(Department, data["department_id"])
    if department is None:
        raise ValidationFailed(
            "Select a department",
            details={"department_id": "Select a department"},
        )

    course.title = data["title"]
    course.credits = data["credits"]
    course.semester = data["semester"]
    course.description = data.get("description")
    course.department_id = department.id
    db.session.commit()

    enrollment_count = Enrollment.query.filter_by(course_id=course.id).count()
    return serialize_course(get_course_model(course.id), enrollment_count)


def delete_course(course_id: int) -> dict:
    """Delete a course if it has no enrollments.

    Raises:
        NotFoundError: If the course does not exist.
        ConflictError: If the course has enrolled students.
    """
    course = get_course_model(course_id)
    if Enrollment.query.filter_by(course_id=course.id).count() > 0:
        raise ConflictError("Cannot delete a course that has enrolled students")

    db.session.delete(course)
    db.session.commit()
    return {"id": course_id, "deleted": True}


def get_course_students(course_id: int) -> list[dict]:
    """Return all students enrolled in a course.

    Raises:
        NotFoundError: If the course does not exist.
    """
    get_course_model(course_id)
    enrollments = (
        Enrollment.query.join(Student, Enrollment.student_id == Student.id)
        .options(joinedload(Enrollment.student))
        .filter(Enrollment.course_id == course_id)
        .order_by(Student.roll_number.asc())
        .all()
    )
    return [
        {
            "enrollment_id": e.id,
            "student": {
                "id": e.student.id,
                "roll_number": e.student.roll_number,
                "first_name": e.student.first_name,
                "last_name": e.student.last_name,
            },
        }
        for e in enrollments
    ]
