from sqlalchemy import and_, func
from sqlalchemy.orm import joinedload

from app.extensions import db
from app.models.course import Course
from app.models.department import Department
from app.models.enrollment import Enrollment
from app.models.student import Student
from app.utils.responses import format_iso_utc


def get_dashboard_stats() -> dict:
    """Return admin dashboard counters, students-per-department, and latest 5 students."""
    total_students = Student.query.filter_by(status="active").count()
    total_courses = Course.query.count()
    total_enrollments = Enrollment.query.count()
    total_departments = Department.query.count()

    dept_rows = (
        db.session.query(Department.code, func.count(Student.id))
        .outerjoin(
            Student,
            and_(
                Student.department_id == Department.id,
                Student.status == "active",
            ),
        )
        .group_by(Department.id, Department.code)
        .order_by(Department.id.asc())
        .all()
    )
    students_by_department = [
        {"code": code, "count": int(count)} for code, count in dept_rows
    ]

    recent = (
        Student.query.options(joinedload(Student.department))
        .order_by(Student.created_at.desc(), Student.id.desc())
        .limit(5)
        .all()
    )
    recent_students = [
        {
            "id": s.id,
            "roll_number": s.roll_number,
            "name": s.full_name,
            "department_code": s.department.code,
            "created_at": format_iso_utc(s.created_at),
        }
        for s in recent
    ]

    return {
        "total_students": total_students,
        "total_courses": total_courses,
        "total_enrollments": total_enrollments,
        "total_departments": total_departments,
        "students_by_department": students_by_department,
        "recent_students": recent_students,
    }
