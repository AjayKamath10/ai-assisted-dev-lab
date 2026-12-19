import secrets
import string
from datetime import datetime, timezone

from sqlalchemy import or_
from sqlalchemy.orm import joinedload, selectinload

from werkzeug.security import generate_password_hash

from app.extensions import db
from app.models import Department, Enrollment, Student, User
from app.utils.errors import ConflictError, NotFoundError, ValidationFailed
from app.utils.grading import calculate_marks


def list_students(filters):
    """Return one filtered student page without loading the complete table."""
    query = (
        Student.query.join(Student.user)
        .options(
            joinedload(Student.user),
            joinedload(Student.department),
        )
    )
    search = filters["q"].strip()
    if search:
        term = f"%{search}%"
        query = query.filter(
            or_(
                Student.first_name.ilike(term),
                Student.last_name.ilike(term),
                Student.roll_number.ilike(term),
                User.email.ilike(term),
            )
        )
    if filters["department_id"] is not None:
        query = query.filter(Student.department_id == filters["department_id"])
    if filters["semester"] is not None:
        query = query.filter(Student.semester == filters["semester"])
    if filters["status"] is not None:
        query = query.filter(Student.status == filters["status"])

    page = query.order_by(Student.first_name, Student.last_name).paginate(
        page=filters["page"],
        per_page=filters["per_page"],
        error_out=False,
    )
    return page.items, page.total, page.pages


def get_student(student_id):
    """Return one student with its department and account, or raise 404."""
    student = (
        Student.query.options(
            joinedload(Student.user),
            joinedload(Student.department),
        )
        .filter_by(id=student_id)
        .first()
    )
    if student is None:
        raise NotFoundError("Student not found")
    return student


def _get_student_with_records(student_id):
    student = (
        Student.query.options(
            joinedload(Student.user),
            joinedload(Student.department),
            selectinload(Student.enrollments).joinedload(Enrollment.course),
            selectinload(Student.enrollments).selectinload(Enrollment.attendance),
            selectinload(Student.enrollments).selectinload(Enrollment.marks),
        )
        .filter_by(id=student_id)
        .first()
    )
    if student is None:
        raise NotFoundError("Student not found")
    return student


def get_student_courses(student_id):
    """Return the student's enrolled courses, or raise 404."""
    student = _get_student_with_records(student_id)
    enrollments = sorted(student.enrollments, key=lambda item: item.course.code)
    return [
        {
            "enrollment_id": enrollment.id,
            "course": _course_summary(enrollment.course),
        }
        for enrollment in enrollments
    ]


def get_attendance_summary(student_id):
    """Return attendance totals per course without dividing by zero."""
    student = _get_student_with_records(student_id)
    summaries = []
    for enrollment in student.enrollments:
        classes_held = len(enrollment.attendance)
        present = sum(record.status == "present" for record in enrollment.attendance)
        percentage = round(present / classes_held * 100, 1) if classes_held else None
        summaries.append(
            {
                "course": _course_summary(enrollment.course),
                "classes_held": classes_held,
                "present": present,
                "percentage": percentage,
                "is_low": percentage is not None and percentage < 75,
            }
        )
    return sorted(summaries, key=lambda item: item["course"]["code"])


def get_student_marks(student_id):
    """Return marks and derived grades for each enrolled course."""
    student = _get_student_with_records(student_id)
    exam_types = ("internal_1", "internal_2", "assignment", "final")
    summaries = []
    for enrollment in student.enrollments:
        marks_by_type = {name: None for name in exam_types}
        for mark in enrollment.marks:
            marks_by_type[mark.exam_type] = {
                "obtained": float(mark.obtained_marks),
                "max": mark.max_marks,
            }
        percentage, grade, grade_points = calculate_marks(enrollment.marks)
        summaries.append(
            {
                "course": _course_summary(enrollment.course),
                "marks": marks_by_type,
                "percentage": percentage,
                "grade": grade,
                "grade_points": grade_points,
            }
        )
    return sorted(summaries, key=lambda item: item["course"]["code"])


def create_student(values):
    """Create a student and login account atomically, returning a one-time password."""
    data = dict(values)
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
    department = db.session.get(Department, data["department_id"])
    if department is None:
        raise ValidationFailed(
            "Please fix the highlighted fields",
            details={"department_id": "Select a department"},
        )

    temporary_password = (
        secrets.choice(string.ascii_letters)
        + secrets.choice(string.digits)
        + secrets.token_urlsafe(8)
    )
    name = f"{data['first_name']} {data['last_name']}"
    user = User(
        email=email,
        password_hash=generate_password_hash(temporary_password),
        role="student",
        display_name=name,
    )
    student = Student(
        user=user,
        department=department,
        **{
            key: value
            for key, value in data.items()
            if key not in {"department_id", "email"}
        },
    )
    db.session.add(student)
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    return student, temporary_password


def update_student(student_id, values):
    """Update profile fields and login email; raise conflict or not found as needed."""
    student = get_student(student_id)
    data = dict(values)
    email = data["email"].strip().lower()
    duplicate = User.query.filter(
        User.email == email,
        User.id != student.user_id,
    ).first()
    if duplicate:
        raise ConflictError(
            "Email already exists",
            details={"email": "Email already exists"},
        )
    department = db.session.get(Department, data["department_id"])
    if department is None:
        raise ValidationFailed(
            "Please fix the highlighted fields",
            details={"department_id": "Select a department"},
        )

    student.user.email = email
    student.user.display_name = f"{data['first_name']} {data['last_name']}"
    student.department = department
    for key, value in data.items():
        if key not in {"email", "department_id"}:
            setattr(student, key, value)
    student.updated_at = datetime.now(timezone.utc)
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    return student


def deactivate_student(student_id):
    """Deactivate a student and account without deleting the student's records."""
    student = get_student(student_id)
    student.status = "inactive"
    student.user.is_active = False
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    return {"id": student.id, "status": student.status}


def reactivate_student(student_id):
    """Reactivate a student and account without changing their history."""
    student = get_student(student_id)
    student.status = "active"
    student.user.is_active = True
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    return {"id": student.id, "status": student.status}


def _course_summary(course):
    return {
        "id": course.id,
        "code": course.code,
        "title": course.title,
    }
