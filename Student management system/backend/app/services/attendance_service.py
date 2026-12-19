from datetime import date

from sqlalchemy import case, func
from sqlalchemy.orm import joinedload

from app.extensions import db
from app.models.attendance import Attendance
from app.models.course import Course
from app.models.enrollment import Enrollment
from app.models.student import Student
from app.utils.errors import NotFoundError, ValidationFailed


def compute_attendance_summary(classes_held: int, present: int) -> tuple[float | None, bool]:
    """Compute attendance percentage (1 decimal) and low-attendance flag (<75%)."""
    if classes_held <= 0:
        return None, False
    percentage = round((present / classes_held) * 100, 1)
    return percentage, percentage < 75.0


def get_course_attendance(course_id: int, target_date: date) -> list[dict]:
    """Return active enrolled students for a course with saved attendance status for a date.

    Raises:
        NotFoundError: If the course does not exist.
    """
    if db.session.get(Course, course_id) is None:
        raise NotFoundError("Course not found")

    enrollments = (
        Enrollment.query.join(Student, Enrollment.student_id == Student.id)
        .options(joinedload(Enrollment.student))
        .filter(Enrollment.course_id == course_id, Student.status == "active")
        .order_by(Student.roll_number.asc())
        .all()
    )

    enrollment_ids = [e.id for e in enrollments]
    status_by_enrollment: dict[int, str] = {}
    if enrollment_ids:
        rows = Attendance.query.filter(
            Attendance.enrollment_id.in_(enrollment_ids),
            Attendance.date == target_date,
        ).all()
        status_by_enrollment = {row.enrollment_id: row.status for row in rows}

    return [
        {
            "student_id": e.student.id,
            "roll_number": e.student.roll_number,
            "name": e.student.full_name,
            "status": status_by_enrollment.get(e.id),
        }
        for e in enrollments
    ]


def save_course_attendance(
    course_id: int, target_date: date, records: list[dict]
) -> dict:
    """Upsert attendance records for a course and date in a single transaction.

    Raises:
        NotFoundError: If the course does not exist.
        ValidationFailed: If the date is in the future or any student is not actively enrolled.
    """
    if db.session.get(Course, course_id) is None:
        raise NotFoundError("Course not found")

    if target_date > date.today():
        raise ValidationFailed(
            "Attendance date cannot be in the future",
            details={"date": "Attendance date cannot be in the future"},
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
    if invalid_details:
        raise ValidationFailed(
            "One or more students are not actively enrolled in this course",
            details=invalid_details,
        )

    enrollment_ids = [enrollment_by_student[r["student_id"]].id for r in records]
    existing_map: dict[int, Attendance] = {}
    if enrollment_ids:
        existing_rows = Attendance.query.filter(
            Attendance.enrollment_id.in_(enrollment_ids),
            Attendance.date == target_date,
        ).all()
        existing_map = {row.enrollment_id: row for row in existing_rows}

    try:
        for rec in records:
            enrollment = enrollment_by_student[rec["student_id"]]
            existing = existing_map.get(enrollment.id)
            if existing is not None:
                existing.status = rec["status"]
            else:
                att = Attendance(
                    enrollment_id=enrollment.id,
                    date=target_date,
                    status=rec["status"],
                )
                db.session.add(att)
                existing_map[enrollment.id] = att
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return {"saved": len(records)}


def get_student_attendance_summary(student_id: int) -> list[dict]:
    """Return per-course attendance summary for a student.

    Raises:
        NotFoundError: If the student does not exist.
    """
    if db.session.get(Student, student_id) is None:
        raise NotFoundError("Student not found")

    rows = (
        db.session.query(
            Course.id,
            Course.code,
            Course.title,
            func.count(Attendance.id).label("classes_held"),
            func.coalesce(
                func.sum(case((Attendance.status == "present", 1), else_=0)), 0
            ).label("present"),
        )
        .select_from(Enrollment)
        .join(Course, Course.id == Enrollment.course_id)
        .outerjoin(Attendance, Attendance.enrollment_id == Enrollment.id)
        .filter(Enrollment.student_id == student_id)
        .group_by(Course.id, Course.code, Course.title)
        .order_by(Course.code.asc())
        .all()
    )

    summary = []
    for row in rows:
        classes_held = int(row.classes_held or 0)
        present = int(row.present or 0)
        percentage, is_low = compute_attendance_summary(classes_held, present)
        summary.append(
            {
                "course": {
                    "id": row.id,
                    "code": row.code,
                    "title": row.title,
                },
                "classes_held": classes_held,
                "present": present,
                "percentage": percentage,
                "is_low": is_low,
            }
        )
    return summary
