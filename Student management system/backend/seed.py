from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
import random

from werkzeug.security import generate_password_hash

from app import create_app
from app.extensions import db
from app.models import Attendance, Course, Department, Enrollment, Mark, Student, User

DEPARTMENTS = [
    ("CSE", "Computer Science and Engineering"),
    ("ISE", "Information Science and Engineering"),
    ("ECE", "Electronics and Communication"),
    ("ME", "Mechanical"),
    ("CE", "Civil"),
]

# (first_name, last_name, gender, dept_code, semester, status)
STUDENTS_DATA = [
    ("Asha", "Rao", "female", "CSE", 3, "active"),
    ("Ravi", "Kumar", "male", "CSE", 3, "active"),
    ("Priya", "Nair", "female", "CSE", 5, "active"),
    ("Karthik", "Shetty", "male", "CSE", 1, "active"),
    ("Ananya", "Sharma", "female", "CSE", 3, "active"),
    ("Vikram", "Joshi", "male", "CSE", 5, "active"),
    ("Meera", "Menon", "female", "CSE", 4, "active"),
    ("Rohan", "Desai", "male", "CSE", 2, "active"),
    ("Sneha", "Patel", "female", "ISE", 3, "active"),
    ("Arjun", "Reddy", "male", "ISE", 5, "active"),
    ("Divya", "Iyer", "female", "ISE", 1, "active"),
    ("Nikhil", "Verma", "male", "ISE", 4, "active"),
    ("Kavya", "Hegde", "female", "ISE", 2, "active"),
    ("Siddharth", "Bhat", "male", "ISE", 6, "active"),
    ("Pooja", "Kulkarni", "female", "ECE", 3, "active"),
    ("Aditya", "Mehta", "male", "ECE", 5, "active"),
    ("Neha", "Gupta", "female", "ECE", 2, "active"),
    ("Manish", "Tiwari", "male", "ECE", 4, "active"),
    ("Lakshmi", "Pillai", "female", "ECE", 6, "active"),
    ("Varun", "Choudhary", "male", "ECE", 1, "active"),
    ("Deepak", "Yadav", "male", "ME", 3, "active"),
    ("Swati", "Mishra", "female", "ME", 5, "active"),
    ("Gaurav", "Saxena", "male", "ME", 2, "active"),
    ("Shruti", "Kamble", "female", "ME", 4, "active"),
    ("Harsh", "Agarwal", "male", "ME", 6, "active"),
    ("Nisha", "Banerjee", "female", "CE", 3, "active"),
    ("Pranav", "Sawant", "male", "CE", 5, "active"),
    ("Ritika", "Srivastava", "female", "CE", 2, "active"),
    # 2 inactive students
    ("Suresh", "Babu", "male", "CSE", 4, "inactive"),
    ("Kiran", "Gowda", "other", "ME", 3, "inactive"),
]

# (code, title, credits, semester, dept_code, description)
COURSES_DATA = [
    ("CS301", "Data Structures", 4, 3, "CSE", "Arrays, linked lists, trees, graphs, and sorting algorithms."),
    ("CS302", "Database Systems", 4, 3, "CSE", "Relational algebra, SQL, normalization, transactions, and indexing."),
    ("CS401", "Operating Systems", 4, 5, "CSE", "Processes, threads, scheduling, memory management, and file systems."),
    ("IS301", "Software Engineering", 3, 3, "ISE", "SDLC, requirements engineering, design patterns, and testing."),
    ("IS302", "Web Technologies", 3, 4, "ISE", "HTTP, REST APIs, modern JavaScript, and full-stack web architecture."),
    ("EC201", "Digital Electronics", 4, 3, "ECE", "Boolean algebra, combinational and sequential logic circuits."),
    ("EC301", "Microprocessors", 3, 5, "ECE", "8086/ARM architecture, assembly programming, and interfacing."),
    ("ME201", "Thermodynamics", 4, 3, "ME", "Laws of thermodynamics, entropy, and power cycles."),
    ("ME301", "Fluid Mechanics", 3, 4, "ME", "Fluid statics, kinematics, Bernoulli equation, and pipe flow."),
    ("CE201", "Structural Analysis", 4, 3, "CE", "Determinate and indeterminate beams, trusses, and frames."),
]

DEPT_ROLL_PREFIX = {
    "CSE": "CS",
    "ISE": "IS",
    "ECE": "EC",
    "ME": "ME",
    "CE": "CE",
}


def _recent_weekdays(count: int) -> list[date]:
    days: list[date] = []
    cursor = date.today() - timedelta(days=1)
    while len(days) < count:
        if cursor.weekday() < 5:
            days.append(cursor)
        cursor -= timedelta(days=1)
    days.reverse()
    return days


def seed_database() -> dict[str, int]:
    rng = random.Random(42)
    app = create_app()

    with app.app_context():
        db.drop_all()
        db.create_all()

        # 1. Departments
        dept_map: dict[str, Department] = {}
        for code, name in DEPARTMENTS:
            dept = Department(code=code, name=name)
            db.session.add(dept)
            dept_map[code] = dept
        db.session.flush()

        # 2. Admin user
        admin = User(
            email="admin@sms.test",
            password_hash=generate_password_hash("Admin@123"),
            role="admin",
            display_name="Admin",
            is_active=True,
        )
        db.session.add(admin)

        # 3. Students (30 total, 2 inactive)
        student_password_hash = generate_password_hash("Student@123")
        base_created = datetime.now(timezone.utc) - timedelta(days=30)
        students: list[Student] = []

        for idx, (first, last, gender, dept_code, sem, status) in enumerate(
            STUDENTS_DATA, start=1
        ):
            email = f"{first.lower()}.{last.lower()}@sms.test"
            prefix = DEPT_ROLL_PREFIX[dept_code]
            roll_number = f"{prefix}24{idx:02d}"
            created_at = base_created + timedelta(hours=idx * 12)

            user = User(
                email=email,
                password_hash=student_password_hash,
                role="student",
                display_name=f"{first} {last}",
                is_active=(status == "active"),
                created_at=created_at,
            )
            db.session.add(user)
            db.session.flush()

            dob_year = 2002 + (idx % 5)
            dob_month = ((idx - 1) % 12) + 1
            dob_day = ((idx * 3) % 27) + 1
            phone = f"{9 - (idx % 4)}{876543200 + idx:09d}"[:10]

            student = Student(
                user_id=user.id,
                roll_number=roll_number,
                first_name=first,
                last_name=last,
                dob=date(dob_year, dob_month, dob_day),
                gender=gender,
                phone=phone,
                address=f"{10 + idx} College Road, Bengaluru",
                department_id=dept_map[dept_code].id,
                semester=sem,
                admission_year=2024 - (sem // 3),
                status=status,
                created_at=created_at,
                updated_at=created_at,
            )
            db.session.add(student)
            students.append(student)
        db.session.flush()

        # 4. Courses (10)
        courses: list[Course] = []
        courses_by_dept: dict[int, list[Course]] = {d.id: [] for d in dept_map.values()}
        for code, title, credits, sem, dept_code, desc in COURSES_DATA:
            course = Course(
                code=code,
                title=title,
                credits=credits,
                semester=sem,
                description=desc,
                department_id=dept_map[dept_code].id,
            )
            db.session.add(course)
            courses.append(course)
            courses_by_dept[course.department_id].append(course)
        db.session.flush()

        # 5. Enrollments (3-5 per active student)
        enrollments: list[Enrollment] = []
        active_students = [s for s in students if s.status == "active"]
        for s in active_students:
            target_count = rng.randint(3, 5)
            dept_courses = list(courses_by_dept[s.department_id])
            other_courses = [c for c in courses if c.department_id != s.department_id]
            rng.shuffle(dept_courses)
            rng.shuffle(other_courses)
            chosen = (dept_courses + other_courses)[:target_count]

            for course in chosen:
                enrollment = Enrollment(
                    student_id=s.id,
                    course_id=course.id,
                    enrolled_on=date.today() - timedelta(days=30),
                )
                db.session.add(enrollment)
                enrollments.append(enrollment)
        db.session.flush()

        # 6. Attendance (12 weekdays per enrollment, some students < 75%)
        class_dates = _recent_weekdays(12)
        attendance_count = 0
        for e in enrollments:
            # Make roughly 1 in 5 student-course enrollments fall below 75%
            is_low_profile = (e.student_id + e.course_id) % 5 == 0
            present_prob = 0.58 if is_low_profile else 0.88
            for d in class_dates:
                status = "present" if rng.random() < present_prob else "absent"
                db.session.add(
                    Attendance(enrollment_id=e.id, date=d, status=status)
                )
                attendance_count += 1

        # 7. Marks (internal_1 for all, internal_2 for ~half, varied scores)
        marks_count = 0
        score_bands = [
            (23, 25),   # O
            (20, 22),   # A+
            (17.5, 19.5),  # A
            (15, 17),   # B+
            (12.5, 14.5),  # B
            (10, 12),   # C
            (5, 9.5),   # F
        ]
        for idx, e in enumerate(enrollments):
            low, high = score_bands[idx % len(score_bands)]
            score1 = round(rng.uniform(low, high) * 2) / 2
            db.session.add(
                Mark(
                    enrollment_id=e.id,
                    exam_type="internal_1",
                    max_marks=25,
                    obtained_marks=Decimal(str(score1)),
                )
            )
            marks_count += 1

            if idx % 2 == 0:
                score2 = round(rng.uniform(low, high) * 2) / 2
                db.session.add(
                    Mark(
                        enrollment_id=e.id,
                        exam_type="internal_2",
                        max_marks=25,
                        obtained_marks=Decimal(str(score2)),
                    )
                )
                marks_count += 1

        db.session.commit()

        return {
            "departments": len(DEPARTMENTS),
            "users": User.query.count(),
            "students": len(students),
            "active_students": len(active_students),
            "courses": len(courses),
            "enrollments": len(enrollments),
            "attendance": attendance_count,
            "marks": marks_count,
        }


if __name__ == "__main__":
    summary = seed_database()
    print(f"Seeded database successfully: {summary}")
