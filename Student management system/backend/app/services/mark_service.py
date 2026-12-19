from decimal import Decimal

from sqlalchemy.orm import joinedload, selectinload

from app.extensions import db
from app.models.course import Course
from app.models.enrollment import Enrollment
from app.models.mark import Mark
from app.models.student import Student
from app.schemas.mark_schema import ALLOWED_EXAM_TYPES
from app.utils.errors import NotFoundError, ValidationFailed


def calculate_grade(percentage: float | None) -> tuple[str | None, int | None]:
    """Map a percentage (0-100) to (letter_grade, grade_points) per requirements 5.6."""
    if percentage is None:
        return None, None
    if percentage >= 90:
        return "O", 10
    if percentage >= 80:
        return "A+", 9
    if percentage >= 70:
        return "A", 8
    if percentage >= 60:
        return "B+", 7
    if percentage >= 50:
        return "B", 6
    if percentage >= 40:
        return "C", 5
    return "F", 0


def _format_mark_number(value) -> int | float:
    num = float(value)
    return int(num) if num.is_integer() else round(num, 2)


def compute_marks_summary(
    mark_rows: list[Mark],
) -> tuple[dict, float | None, str | None, int | None]:
    """Compute structured marks dict, course percentage, grade, and grade_points."""
    marks_map: dict[str, dict | None] = {exam: None for exam in ALLOWED_EXAM_TYPES}
    total_obtained = 0.0
    total_max = 0

    for row in mark_rows:
        obtained = float(row.obtained_marks)
        max_val = int(row.max_marks)
        marks_map[row.exam_type] = {
            "obtained": _format_mark_number(obtained),
            "max": max_val,
        }
        total_obtained += obtained
        total_max += max_val

    if total_max <= 0:
        return marks_map, None, None, None

    percentage = round((total_obtained / total_max) * 100, 1)
    grade, grade_points = calculate_grade(percentage)
    return marks_map, percentage, grade, grade_points


def get_course_marks(course_id: int) -> list[dict]:
    """Return active enrolled students of a course with their marks, percentage, and grade.

    Raises:
        NotFoundError: If the course does not exist.
    """
    if db.session.get(Course, course_id) is None:
        raise NotFoundError("Course not found")

    enrollments = (
        Enrollment.query.join(Student, Enrollment.student_id == Student.id)
        .options(joinedload(Enrollment.student), selectinload(Enrollment.marks))
        .filter(Enrollment.course_id == course_id, Student.status == "active")
        .order_by(Student.roll_number.asc())
        .all()
    )

    result = []
    for e in enrollments:
        marks_map, percentage, grade, _grade_points = compute_marks_summary(e.marks)
        result.append(
            {
                "student_id": e.student.id,
                "roll_number": e.student.roll_number,
                "name": e.student.full_name,
                "marks": marks_map,
                "percentage": percentage,
                "grade": grade,
            }
        )
    return result


def save_course_marks(
    course_id: int, exam_type: str, max_marks: int, records: list[dict]
) -> dict:
    """Upsert marks for one assessment type across students of a course in one transaction.

    Raises:
        NotFoundError: If the course does not exist.
        ValidationFailed: If exam_type, max_marks, obtained_marks, or enrollment is invalid.
    """
    if db.session.get(Course, course_id) is None:
        raise NotFoundError("Course not found")

    if exam_type not in ALLOWED_EXAM_TYPES:
        raise ValidationFailed(
            "Invalid assessment type",
            details={"exam_type": "Invalid assessment type"},
        )

    if max_marks < 1 or max_marks > 100:
        raise ValidationFailed(
            "Max marks must be 1-100",
            details={"max_marks": "Max marks must be 1-100"},
        )

    enrollments = (
        Enrollment.query.join(Student, Enrollment.student_id == Student.id)
        .filter(Enrollment.course_id == course_id, Student.status == "active")
        .all()
    )
    enrollment_by_student = {e.student_id: e for e in enrollments}

    invalid_details: dict[str, str] = {}
    for idx, rec in enumerate(records):
        if rec["student_id"] not in enrollment_by_student:
            invalid_details[f"records.{idx}.student_id"] = (
                "Student is not actively enrolled in this course"
            )
        obtained = rec["obtained_marks"]
        if obtained < 0 or obtained > max_marks:
            invalid_details[f"records.{idx}.obtained_marks"] = (
                f"Marks must be between 0 and {max_marks}"
            )
    if invalid_details:
        raise ValidationFailed(
            "Please fix the highlighted fields",
            details=invalid_details,
        )

    enrollment_ids = [enrollment_by_student[r["student_id"]].id for r in records]
    existing_map: dict[int, Mark] = {}
    if enrollment_ids:
        existing_rows = Mark.query.filter(
            Mark.enrollment_id.in_(enrollment_ids),
            Mark.exam_type == exam_type,
        ).all()
        existing_map = {row.enrollment_id: row for row in existing_rows}

    try:
        for rec in records:
            enrollment = enrollment_by_student[rec["student_id"]]
            obtained_dec = Decimal(str(round(float(rec["obtained_marks"]), 2)))
            existing = existing_map.get(enrollment.id)
            if existing is not None:
                existing.max_marks = max_marks
                existing.obtained_marks = obtained_dec
            else:
                mark = Mark(
                    enrollment_id=enrollment.id,
                    exam_type=exam_type,
                    max_marks=max_marks,
                    obtained_marks=obtained_dec,
                )
                db.session.add(mark)
                existing_map[enrollment.id] = mark
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return {"saved": len(records)}


def get_student_marks(student_id: int) -> list[dict]:
    """Return marks, percentage, grade, and grade_points per enrolled course for a student.

    Raises:
        NotFoundError: If the student does not exist.
    """
    if db.session.get(Student, student_id) is None:
        raise NotFoundError("Student not found")

    enrollments = (
        Enrollment.query.join(Course, Enrollment.course_id == Course.id)
        .options(joinedload(Enrollment.course), selectinload(Enrollment.marks))
        .filter(Enrollment.student_id == student_id)
        .order_by(Course.code.asc())
        .all()
    )

    result = []
    for e in enrollments:
        marks_map, percentage, grade, grade_points = compute_marks_summary(e.marks)
        result.append(
            {
                "course": {
                    "id": e.course.id,
                    "code": e.course.code,
                    "title": e.course.title,
                },
                "marks": marks_map,
                "percentage": percentage,
                "grade": grade,
                "grade_points": grade_points,
            }
        )
    return result
