from app.models.attendance import Attendance
from app.models.course import Course
from app.models.department import Department
from app.models.enrollment import Enrollment
from app.models.mark import Mark
from app.models.student import Student
from app.models.user import User

__all__ = [
    "User",
    "Department",
    "Student",
    "Course",
    "Enrollment",
    "Attendance",
    "Mark",
]
