from datetime import date

from sqlalchemy.orm import joinedload

from app.extensions import db
from app.models import Attendance, Course, Enrollment, Student, User
from app.utils.errors import NotFoundError, ValidationFailed


def get_roster(course_id, attendance_date):
    """Return active enrolled students with saved status for the selected date."""
    course = db.session.get(Course, course_id)
    if course is None:
        raise NotFoundError("Course not found")
    enrollments = (
        Enrollment.query.join(Enrollment.student)
        .join(Student.user)
        .options(
            joinedload(Enrollment.student).joinedload(Student.user),
        )
        .filter(
            Enrollment.course_id == course_id,
            Student.status == "active",
            User.is_active.is_(True),
        )
        .order_by(Student.roll_number)
        .all()
    )
    saved = {
        record.enrollment_id: record.status
        for record in Attendance.query.filter(
            Attendance.date == attendance_date,
            Attendance.enrollment_id.in_([item.id for item in enrollments]),
        ).all()
    } if enrollments else {}
    return [
        {
            "student_id": enrollment.student.id,
            "roll_number": enrollment.student.roll_number,
            "name": f"{enrollment.student.first_name} {enrollment.student.last_name}",
            "status": saved.get(enrollment.id),
        }
        for enrollment in enrollments
    ]


def save_attendance(course_id, attendance_date, records):
    """Validate the complete roster and atomically upsert attendance for one course date."""
    if attendance_date > date.today():
        raise ValidationFailed(
            "Please fix the highlighted fields",
            details={"date": "Attendance date cannot be in the future"},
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
            errors[f"records.{index}.student_id"] = "Duplicate student in attendance roster"
        seen.add(student_id)
        if student_id not in enrollments_by_student:
            errors[f"records.{index}.student_id"] = (
                "Student is not actively enrolled in this course"
            )
    if errors:
        raise ValidationFailed("Please fix the highlighted fields", details=errors)

    try:
        for record in records:
            enrollment = enrollments_by_student[record["student_id"]]
            attendance = Attendance.query.filter_by(
                enrollment_id=enrollment.id,
                date=attendance_date,
            ).first()
            if attendance is None:
                attendance = Attendance(
                    enrollment_id=enrollment.id,
                    date=attendance_date,
                    status=record["status"],
                )
                db.session.add(attendance)
            else:
                attendance.status = record["status"]
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    return {"saved": len(records)}
