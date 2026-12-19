from datetime import datetime, timezone

from sqlalchemy import func, or_
from sqlalchemy.orm import joinedload
from werkzeug.security import generate_password_hash

from app.extensions import db
from app.models.course import Course
from app.models.department import Department
from app.models.enrollment import Enrollment
from app.models.student import Student
from app.models.user import User
from app.utils.errors import (
    BadRequestError,
    ConflictError,
    ForbiddenError,
    NotFoundError,
    ValidationFailed,
)
from app.utils.pagination import paginate
from app.utils.responses import format_iso_utc
from app.utils.security import generate_temp_password

ALLOWED_SORTS = {
    "name": (Student.first_name.asc(), Student.last_name.asc()),
    "-name": (Student.first_name.desc(), Student.last_name.desc()),
    "roll_number": (Student.roll_number.asc(),),
    "-roll_number": (Student.roll_number.desc(),),
    "semester": (Student.semester.asc(), Student.first_name.asc()),
    "-semester": (Student.semester.desc(), Student.first_name.asc()),
}


def serialize_student(student: Student) -> dict:
    """Serialize a Student model with department and user email."""
    return {
        "id": student.id,
        "roll_number": student.roll_number,
        "first_name": student.first_name,
        "last_name": student.last_name,
        "email": student.user.email,
        "dob": student.dob.isoformat(),
        "gender": student.gender,
        "phone": student.phone,
        "address": student.address,
        "department": {
            "id": student.department.id,
            "code": student.department.code,
            "name": student.department.name,
        },
        "semester": student.semester,
        "admission_year": student.admission_year,
        "status": student.status,
        "created_at": format_iso_utc(student.created_at),
    }


def list_students(
    q: str | None = None,
    department_id: int | None = None,
    semester: int | None = None,
    status: str | None = None,
    sort: str = "name",
    page: int = 1,
    per_page: int = 10,
) -> tuple[list[dict], dict]:
    """List students with search, filters, sorting, and pagination.

    Raises:
        BadRequestError: If status or sort query parameter is invalid.
    """
    if status is not None and status not in ("active", "inactive"):
        raise BadRequestError("Status must be 'active' or 'inactive'")

    order_clauses = ALLOWED_SORTS.get(sort)
    if order_clauses is None:
        raise BadRequestError(
            "Sort must be one of name, -name, roll_number, -roll_number, semester, -semester"
        )

    query = (
        Student.query.join(User, Student.user_id == User.id)
        .options(joinedload(Student.user), joinedload(Student.department))
    )

    if q:
        pattern = f"%{q.strip()}%"
        full_name_expr = Student.first_name + " " + Student.last_name
        query = query.filter(
            or_(
                Student.first_name.ilike(pattern),
                Student.last_name.ilike(pattern),
                full_name_expr.ilike(pattern),
                Student.roll_number.ilike(pattern),
                User.email.ilike(pattern),
            )
        )

    if department_id is not None:
        query = query.filter(Student.department_id == department_id)
    if semester is not None:
        query = query.filter(Student.semester == semester)
    if status is not None:
        query = query.filter(Student.status == status)

    query = query.order_by(*order_clauses)
    items, meta = paginate(query, page, per_page)
    return [serialize_student(s) for s in items], meta


def get_student_model(student_id: int) -> Student:
    """Fetch a Student ORM object by id or raise NotFoundError."""
    student = (
        Student.query.options(joinedload(Student.user), joinedload(Student.department))
        .filter_by(id=student_id)
        .first()
    )
    if student is None:
        raise NotFoundError("Student not found")
    return student


def get_student(student_id: int) -> dict:
    """Return a single serialized student by id."""
    return serialize_student(get_student_model(student_id))


def get_student_by_user_id(user_id: int) -> Student:
    """Return the Student model linked to user_id or raise ForbiddenError."""
    student = (
        Student.query.options(joinedload(Student.user), joinedload(Student.department))
        .filter_by(user_id=user_id)
        .first()
    )
    if student is None:
        raise ForbiddenError("No student profile associated with this account")
    return student


def create_student(data: dict) -> dict:
    """Create a student and linked login account in one transaction.

    Raises:
        ValidationFailed: If department_id does not exist.
        ConflictError: If roll_number or email already exists.
    """
    department = db.session.get(Department, data["department_id"])
    if department is None:
        raise ValidationFailed(
            "Select a department",
            details={"department_id": "Select a department"},
        )

    if Student.query.filter_by(roll_number=data["roll_number"]).first():
        raise ConflictError(
            "Roll number already exists",
            details={"roll_number": "Roll number already exists"},
        )

    email = data["email"].strip().lower()
    if User.query.filter_by(email=email).first():
        raise ConflictError(
            "Email already exists",
            details={"email": "Email already exists"},
        )

    temp_password = generate_temp_password()
    display_name = f"{data['first_name']} {data['last_name']}".strip()

    try:
        user = User(
            email=email,
            password_hash=generate_password_hash(temp_password),
            role="student",
            display_name=display_name,
            is_active=True,
        )
        db.session.add(user)
        db.session.flush()

        student = Student(
            user_id=user.id,
            roll_number=data["roll_number"],
            first_name=data["first_name"],
            last_name=data["last_name"],
            dob=data["dob"],
            gender=data["gender"],
            phone=data.get("phone"),
            address=data.get("address"),
            department_id=department.id,
            semester=data["semester"],
            admission_year=data["admission_year"],
            status="active",
        )
        db.session.add(student)
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    student = get_student_model(student.id)
    result = serialize_student(student)
    result["temp_password"] = temp_password
    return result


def update_student(student_id: int, data: dict) -> dict:
    """Update an existing student (roll_number is never changed).

    Raises:
        NotFoundError: If the student does not exist.
        ValidationFailed: If department_id does not exist.
        ConflictError: If the updated email belongs to another user.
    """
    student = get_student_model(student_id)

    department = db.session.get(Department, data["department_id"])
    if department is None:
        raise ValidationFailed(
            "Select a department",
            details={"department_id": "Select a department"},
        )

    email = data["email"].strip().lower()
    existing_email_user = User.query.filter(
        User.email == email, User.id != student.user_id
    ).first()
    if existing_email_user:
        raise ConflictError(
            "Email already exists",
            details={"email": "Email already exists"},
        )

    try:
        student.first_name = data["first_name"]
        student.last_name = data["last_name"]
        student.dob = data["dob"]
        student.gender = data["gender"]
        student.phone = data.get("phone")
        student.address = data.get("address")
        student.department_id = department.id
        student.semester = data["semester"]
        student.admission_year = data["admission_year"]
        student.updated_at = datetime.now(timezone.utc)

        student.user.email = email
        student.user.display_name = f"{student.first_name} {student.last_name}".strip()
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return serialize_student(get_student_model(student.id))


def deactivate_student(student_id: int) -> dict:
    """Soft-delete (deactivate) a student and disable their login account.

    Raises:
        NotFoundError: If the student does not exist.
    """
    student = get_student_model(student_id)
    student.status = "inactive"
    student.user.is_active = False
    student.updated_at = datetime.now(timezone.utc)
    db.session.commit()
    return {"id": student.id, "status": "inactive"}


def reactivate_student(student_id: int) -> dict:
    """Reactivate a student and re-enable their login account.

    Raises:
        NotFoundError: If the student does not exist.
    """
    student = get_student_model(student_id)
    student.status = "active"
    student.user.is_active = True
    student.updated_at = datetime.now(timezone.utc)
    db.session.commit()
    return {"id": student.id, "status": "active"}


def get_student_courses(student_id: int) -> list[dict]:
    """Return enrolled courses for a given student.

    Raises:
        NotFoundError: If the student does not exist.
    """
    get_student_model(student_id)
    enrollments = (
        Enrollment.query.options(
            joinedload(Enrollment.course).joinedload(Course.department)
        )
        .filter_by(student_id=student_id)
        .join(Course, Enrollment.course_id == Course.id)
        .order_by(Course.code.asc())
        .all()
    )

    course_ids = [e.course_id for e in enrollments]
    counts: dict[int, int] = {}
    if course_ids:
        rows = (
            db.session.query(Enrollment.course_id, func.count(Enrollment.id))
            .filter(Enrollment.course_id.in_(course_ids))
            .group_by(Enrollment.course_id)
            .all()
        )
        counts = {course_id: cnt for course_id, cnt in rows}

    return [
        {
            "enrollment_id": e.id,
            "course": {
                "id": e.course.id,
                "code": e.course.code,
                "title": e.course.title,
                "credits": e.course.credits,
                "semester": e.course.semester,
                "description": e.course.description,
                "department": {
                    "id": e.course.department.id,
                    "code": e.course.department.code,
                    "name": e.course.department.name,
                },
                "enrollment_count": counts.get(e.course.id, 0),
            },
        }
        for e in enrollments
    ]
