from datetime import date

from app.extensions import db
from app.models.course import Course
from app.models.enrollment import Enrollment
from app.models.student import Student
from app.utils.errors import ConflictError, NotFoundError, ValidationFailed


def enroll_student(student_id: int, course_id: int) -> dict:
    """Enroll an active student in a course.

    Raises:
        NotFoundError: If student or course does not exist.
        ValidationFailed: If the student is inactive.
        ConflictError: If the student is already enrolled in the course.
    """
    student = db.session.get(Student, student_id)
    if student is None:
        raise NotFoundError("Student not found")

    course = db.session.get(Course, course_id)
    if course is None:
        raise NotFoundError("Course not found")

    if student.status != "active":
        raise ValidationFailed(
            "Inactive students cannot be enrolled",
            details={"student_id": "Inactive students cannot be enrolled"},
        )

    existing = Enrollment.query.filter_by(
        student_id=student_id, course_id=course_id
    ).first()
    if existing is not None:
        raise ConflictError("Student is already enrolled in this course")

    enrollment = Enrollment(
        student_id=student_id,
        course_id=course_id,
        enrolled_on=date.today(),
    )
    db.session.add(enrollment)
    db.session.commit()

    return {
        "id": enrollment.id,
        "student_id": enrollment.student_id,
        "course_id": enrollment.course_id,
        "enrolled_on": enrollment.enrolled_on.isoformat(),
    }


def unenroll_student(enrollment_id: int) -> dict:
    """Remove an enrollment and cascade-delete its attendance and marks.

    Raises:
        NotFoundError: If the enrollment does not exist.
    """
    enrollment = db.session.get(Enrollment, enrollment_id)
    if enrollment is None:
        raise NotFoundError("Enrollment not found")

    db.session.delete(enrollment)
    db.session.commit()
    return {"id": enrollment_id, "deleted": True}
