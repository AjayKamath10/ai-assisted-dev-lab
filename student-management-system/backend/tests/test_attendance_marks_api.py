from datetime import date, timedelta

from flask_jwt_extended import create_access_token
from werkzeug.security import generate_password_hash

from app.extensions import db
from app.models import Course, Department, Enrollment, Student, User


def _admin_headers(app):
    with app.app_context():
        admin = User(
            email="admin@sms.test",
            password_hash=generate_password_hash("Admin@123"),
            role="admin",
            display_name="Admin",
        )
        db.session.add(admin)
        db.session.commit()
        token = create_access_token(
            identity=str(admin.id),
            additional_claims={"role": "admin"},
        )
    return {"Authorization": f"Bearer {token}"}


def _create_roster(app):
    with app.app_context():
        department = Department(code="CSE", name="Computer Science")
        db.session.add(department)
        user = User(
            email="student@sms.test",
            password_hash=generate_password_hash("Student@123"),
            role="student",
            display_name="Asha Rao",
        )
        student = Student(
            user=user,
            roll_number="CS2401",
            first_name="Asha",
            last_name="Rao",
            dob=date(2005, 1, 1),
            gender="female",
            department=department,
            semester=3,
            admission_year=2024,
        )
        course = Course(
            code="CS301",
            title="Data Structures",
            credits=4,
            semester=3,
            department=department,
        )
        db.session.add_all([student, course])
        db.session.flush()
        enrollment = Enrollment(student=student, course=course)
        db.session.add(enrollment)
        db.session.commit()
        return course.id, student.id


def test_attendance_api_reads_and_saves_roster(app, client):
    headers = _admin_headers(app)
    course_id, student_id = _create_roster(app)
    attendance_date = (date.today() - timedelta(days=1)).isoformat()

    before = client.get(
        f"/api/v1/attendance?course_id={course_id}&date={attendance_date}",
        headers=headers,
    )
    saved = client.put(
        "/api/v1/attendance",
        json={
            "course_id": course_id,
            "date": attendance_date,
            "records": [{"student_id": student_id, "status": "absent"}],
        },
        headers=headers,
    )
    after = client.get(
        f"/api/v1/attendance?course_id={course_id}&date={attendance_date}",
        headers=headers,
    )

    assert before.status_code == 200
    assert before.json["data"][0]["status"] is None
    assert saved.status_code == 200
    assert saved.json["data"]["saved"] == 1
    assert after.json["data"][0]["status"] == "absent"


def test_attendance_api_rejects_future_date(app, client):
    headers = _admin_headers(app)
    course_id, student_id = _create_roster(app)
    future_date = (date.today() + timedelta(days=1)).isoformat()

    response = client.put(
        "/api/v1/attendance",
        json={
            "course_id": course_id,
            "date": future_date,
            "records": [{"student_id": student_id, "status": "present"}],
        },
        headers=headers,
    )

    assert response.status_code == 422
    assert response.json["error"]["details"]["date"]


def test_marks_api_rejects_obtained_marks_above_maximum(app, client):
    headers = _admin_headers(app)
    course_id, student_id = _create_roster(app)

    response = client.put(
        "/api/v1/marks",
        json={
            "course_id": course_id,
            "exam_type": "internal_1",
            "max_marks": 25,
            "records": [{"student_id": student_id, "obtained_marks": 26}],
        },
        headers=headers,
    )

    assert response.status_code == 422
    assert response.json["error"]["details"]["records"]["0"]["obtained_marks"] == (
        "Marks must be between 0 and 25"
    )
