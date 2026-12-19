from datetime import date

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import joinedload

from app.extensions import db
from app.models import Course, Enrollment, Student
from app.utils.errors import ConflictError, NotFoundError, ValidationFailed


def create_enrollment(student_id, course_id):
    """Enroll an active student in a course; reject missing, inactive, or duplicate data."""
    student = db.session.get(Student, student_id)
    if student is None:
        raise NotFoundError("Student not found")
    course = db.session.get(Course, course_id)
    if course is None:
        raise NotFoundError("Course not found")
    if student.status != "active" or not student.user.is_active:
        raise ValidationFailed("Inactive students cannot be enrolled")
    if Enrollment.query.filter_by(student_id=student.id, course_id=course.id).first():
        raise ConflictError("Student is already enrolled in this course")

    enrollment = Enrollment(student=student, course=course, enrolled_on=date.today())
    db.session.add(enrollment)
    try:
        db.session.commit()
    except IntegrityError as error:
        db.session.rollback()
        raise ConflictError("Student is already enrolled in this course") from error
    except Exception:
        db.session.rollback()
        raise
    return {
        "id": enrollment.id,
        "student_id": enrollment.student_id,
        "course_id": enrollment.course_id,
        "enrolled_on": enrollment.enrolled_on.isoformat(),
    }


def delete_enrollment(enrollment_id):
    """Delete an enrollment and rely on SQLite foreign-key cascades for records."""
    enrollment = (
        Enrollment.query.options(
            joinedload(Enrollment.attendance),
            joinedload(Enrollment.marks),
        )
        .filter_by(id=enrollment_id)
        .first()
    )
    if enrollment is None:
        raise NotFoundError("Enrollment not found")
    db.session.delete(enrollment)
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
