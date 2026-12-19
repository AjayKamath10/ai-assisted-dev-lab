import random
from datetime import date, timedelta

from werkzeug.security import generate_password_hash

from app import create_app
from app.extensions import db
from app.models import Attendance, Course, Department, Enrollment, Mark, Student, User

DEPARTMENT_DATA = [
    ("CSE", "Computer Science and Engineering"),
    ("ISE", "Information Science and Engineering"),
    ("ECE", "Electronics and Communication"),
    ("ME", "Mechanical Engineering"),
    ("CE", "Civil Engineering"),
]

STUDENT_DATA = [
    ("Asha", "Rao", "female"),
    ("Ravi", "Kumar", "male"),
    ("Meera", "Nair", "female"),
    ("Arjun", "Shah", "male"),
    ("Diya", "Patel", "female"),
    ("Kabir", "Das", "male"),
    ("Ananya", "Iyer", "female"),
    ("Vihaan", "Reddy", "male"),
    ("Isha", "Menon", "female"),
    ("Aditya", "Joshi", "male"),
    ("Sana", "Khan", "female"),
    ("Neil", "D'Souza", "male"),
    ("Priya", "Bose", "female"),
    ("Dev", "Kulkarni", "male"),
    ("Tara", "Shetty", "female"),
    ("Nikhil", "Verma", "male"),
    ("Riya", "Kapoor", "female"),
    ("Karan", "Malhotra", "male"),
    ("Maya", "Pillai", "female"),
    ("Ishaan", "Gupta", "male"),
    ("Nisha", "Raman", "female"),
    ("Yash", "Bhat", "male"),
    ("Zoya", "Ali", "female"),
    ("Om", "Desai", "male"),
    ("Kavya", "Rao", "female"),
    ("Aarav", "Mishra", "male"),
    ("Leela", "Krishnan", "female"),
    ("Rohan", "Naik", "male"),
    ("Anika", "Paul", "female"),
    ("Siddharth", "Jain", "male"),
]

COURSE_DATA = [
    ("CS301", "Data Structures", 4, "CSE", 3, "Arrays, lists, trees, and graphs."),
    ("CS302", "Database Systems", 4, "CSE", 3, "Relational data and SQL."),
    ("CS201", "Discrete Mathematics", 3, "CSE", 2, "Logic, sets, and combinatorics."),
    ("IS201", "Software Engineering", 3, "ISE", 2, "Software process and design."),
    ("IS301", "Web Development", 3, "ISE", 3, "Web application fundamentals."),
    ("EC201", "Digital Electronics", 4, "ECE", 2, "Digital circuits and logic."),
    ("EC301", "Signals and Systems", 4, "ECE", 3, "Signals, systems, and transforms."),
    ("ME201", "Thermodynamics", 3, "ME", 2, "Thermodynamic principles."),
    ("ME301", "Fluid Mechanics", 4, "ME", 3, "Fluid properties and flow."),
    ("CE201", "Structural Analysis", 3, "CE", 2, "Analysis of structural systems."),
]

ROLL_PREFIX = {"CSE": "CS", "ISE": "IS", "ECE": "EC", "ME": "ME", "CE": "CE"}


def seed_database():
    """Reset and populate the local demo database."""
    db.drop_all()
    db.create_all()

    departments = {
        code: Department(code=code, name=name)
        for code, name in DEPARTMENT_DATA
    }
    db.session.add_all(departments.values())
    db.session.flush()

    admin = User(
        email="admin@sms.test",
        password_hash=generate_password_hash("Admin@123"),
        role="admin",
        display_name="Admin",
    )
    db.session.add(admin)

    students = []
    for index, (first_name, last_name, gender) in enumerate(STUDENT_DATA, start=1):
        department_code = DEPARTMENT_DATA[(index - 1) % len(DEPARTMENT_DATA)][0]
        email_name = f"{first_name}.{last_name}".replace("'", "").lower()
        user = User(
            email=f"{email_name}@sms.test",
            password_hash=generate_password_hash("Student@123"),
            role="student",
            display_name=f"{first_name} {last_name}",
        )
        student = Student(
            user=user,
            roll_number=f"{ROLL_PREFIX[department_code]}24{index:02d}",
            first_name=first_name,
            last_name=last_name,
            dob=date(2005, (index - 1) % 12 + 1, min((index - 1) % 27 + 1, 28)),
            gender=gender,
            phone=f"{9000000000 + index}",
            department=departments[department_code],
            semester=(index - 1) % 6 + 1,
            admission_year=2024,
            status="inactive" if index in (29, 30) else "active",
        )
        db.session.add_all((user, student))
        students.append(student)

    courses = []
    for code, title, credits, department_code, semester, description in COURSE_DATA:
        course = Course(
            code=code,
            title=title,
            credits=credits,
            department=departments[department_code],
            semester=semester,
            description=description,
        )
        db.session.add(course)
        courses.append(course)
    db.session.flush()

    random.seed(42)
    enrollments = []
    for student in students:
        if student.status != "active":
            continue
        selected_courses = random.sample(courses, random.randint(3, 5))
        for course in selected_courses:
            enrollment = Enrollment(student=student, course=course)
            db.session.add(enrollment)
            enrollments.append(enrollment)
    db.session.flush()

    attendance_dates = _recent_weekdays(date.today(), count=12)
    for enrollment in enrollments:
        for index, attendance_date in enumerate(attendance_dates):
            is_low_attendance = enrollment.student_id % 7 == 0
            absent = (is_low_attendance and index < 5) or (
                not is_low_attendance and (enrollment.student_id + index) % 9 == 0
            )
            db.session.add(
                Attendance(
                    enrollment=enrollment,
                    date=attendance_date,
                    status="absent" if absent else "present",
                )
            )
        db.session.add(
            Mark(
                enrollment=enrollment,
                exam_type="internal_1",
                max_marks=25,
                obtained_marks=random.randint(8, 25),
            )
        )
        if enrollment.student_id % 2 == 0:
            db.session.add(
                Mark(
                    enrollment=enrollment,
                    exam_type="internal_2",
                    max_marks=25,
                    obtained_marks=random.randint(8, 25),
                )
            )

    db.session.commit()
    return {
        "departments": len(departments),
        "students": len(students),
        "courses": len(courses),
        "enrollments": len(enrollments),
    }


def _recent_weekdays(today, count):
    dates = []
    current = today
    while len(dates) < count:
        if current.weekday() < 5:
            dates.append(current)
        current -= timedelta(days=1)
    return list(reversed(dates))


if __name__ == "__main__":
    app = create_app()
    with app.app_context():
        counts = seed_database()
        app.logger.info("Demo database reset and seeded: %s", counts)
