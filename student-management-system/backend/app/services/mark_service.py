from collections import defaultdict
from decimal import Decimal

from sqlalchemy.orm import joinedload

from app.extensions import db
from app.models import Course, Enrollment, Mark, Student, User
from app.utils.errors import NotFoundError, ValidationFailed
from app.utils.grading import calculate_marks


def get_course_marks(course_id):
    """Return all active course students and their assessments with derived grades."""
    course = db.session.get(Course, course_id)
    if course is None:
        raise NotFoundError("Course not found")
    enrollments = (
        Enrollment.query.join(Enrollment.student)
        .join(Student.user)
        .options(
            joinedload(Enrollment.student).joinedload(Student.user),
            joinedload(Enrollment.marks),
        )
        .filter(
            Enrollment.course_id == course_id,
            Student.status == "active",
            User.is_active.is_(True),
        )
        .order_by(Student.roll_number)
        .all()
    )
    results = []
    for enrollment in enrollments:
        assessment_data = {exam_type: None for exam_type in (
            "internal_1",
            "internal_2",
            "assignment",
            "final",
        )}
        for mark in enrollment.marks:
            assessment_data[mark.exam_type] = {
                "obtained": float(mark.obtained_marks),
                "max": mark.max_marks,
            }
        percentage, grade, _points = calculate_marks(enrollment.marks)
        results.append(
            {
                "student_id": enrollment.student.id,
                "roll_number": enrollment.student.roll_number,
                "name": (
                    f"{enrollment.student.first_name} "
                    f"{enrollment.student.last_name}"
                ),
                "marks": assessment_data,
                "percentage": percentage,
                "grade": grade,
            }
        )
    return results


def save_course_marks(course_id, exam_type, max_marks, records):
    """Validate the complete roster and atomically upsert one assessment."""
    if exam_type not in {"internal_1", "internal_2", "assignment", "final"}:
        raise ValidationFailed(
            "Please fix the highlighted fields",
            details={"exam_type": "Select an assessment type"},
        )
    if not 1 <= max_marks <= 100:
        raise ValidationFailed(
            "Please fix the highlighted fields",
            details={"max_marks": "Max marks must be 1-100"},
        )
    course = db.session.get(Course, course_id)
    if course is None:
        raise NotFoundError("Course not found")

    enrollments = (
        Enrollment.query.join(Enrollment.student)
        .join(Student.user)
        .filter(
            Enrollment.course_id == course_id,
            Student.status == "active",
            User.is_active.is_(True),
        )
        .all()
    )
    enrollments_by_student = {item.student_id: item for item in enrollments}
    seen = set()
    errors = {}
    for index, record in enumerate(records):
        student_id = record["student_id"]
        if student_id in seen:
            errors[f"records.{index}.student_id"] = "Duplicate student in marks roster"
        seen.add(student_id)
        if student_id not in enrollments_by_student:
            errors[f"records.{index}.student_id"] = (
                "Student is not actively enrolled in this course"
            )
        if record["obtained_marks"] < 0 or record["obtained_marks"] > max_marks:
            errors[f"records.{index}.obtained_marks"] = (
                f"Marks must be between 0 and {max_marks}"
            )
    if errors:
        raise ValidationFailed("Please fix the highlighted fields", details=errors)

    try:
        for record in records:
            enrollment = enrollments_by_student[record["student_id"]]
            mark = Mark.query.filter_by(
                enrollment_id=enrollment.id,
                exam_type=exam_type,
            ).first()
            if mark is None:
                mark = Mark(
                    enrollment_id=enrollment.id,
                    exam_type=exam_type,
                    max_marks=max_marks,
                    obtained_marks=Decimal(str(record["obtained_marks"])),
                )
                db.session.add(mark)
            else:
                mark.max_marks = max_marks
                mark.obtained_marks = Decimal(str(record["obtained_marks"]))
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    return {"saved": len(records)}
