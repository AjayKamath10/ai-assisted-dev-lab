from sqlalchemy import func
from sqlalchemy.orm import joinedload

from app.extensions import db
from app.models import Course, Department, Enrollment, Student


def get_dashboard_stats():
    """Return admin dashboard totals, department counts, and the five newest students."""
    total_students = Student.query.filter_by(status="active").count()
    total_courses = Course.query.count()
    total_enrollments = Enrollment.query.count()
    total_departments = Department.query.count()
    department_counts = (
        db.session.query(
            Department.code,
            func.count(Student.id).label("count"),
        )
        .outerjoin(
            Student,
            (Student.department_id == Department.id) & (Student.status == "active"),
        )
        .group_by(Department.id)
        .order_by(Department.code)
        .all()
    )
    recent_students = (
        Student.query.options(
            joinedload(Student.department),
            joinedload(Student.user),
        )
        .order_by(Student.created_at.desc(), Student.id.desc())
        .limit(5)
        .all()
    )
    return {
        "total_students": total_students,
        "total_courses": total_courses,
        "total_enrollments": total_enrollments,
        "total_departments": total_departments,
        "students_by_department": [
            {"code": code, "count": count} for code, count in department_counts
        ],
        "recent_students": [
            {
                "id": student.id,
                "roll_number": student.roll_number,
                "name": f"{student.first_name} {student.last_name}",
                "department_code": student.department.code,
                "created_at": student.created_at.isoformat().replace("+00:00", "Z"),
            }
            for student in recent_students
        ],
    }
