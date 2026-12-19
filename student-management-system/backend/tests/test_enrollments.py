from datetime import date

from flask_jwt_extended import create_access_token

from app.extensions import db
from app.models import Attendance, Course, Enrollment, Mark, Student, User
from seed import seed_database


def _admin_headers(app):
    with app.app_context():
        seed_database()
        admin_id = User.query.filter_by(role="admin").one().id
        token = create_access_token(
            identity=str(admin_id),
            additional_claims={"role": "admin"},
        )
    return {"Authorization": f"Bearer {token}"}


def test_duplicate_enrollment_returns_conflict(app, client):
    headers = _admin_headers(app)
    with app.app_context():
        enrollment = Enrollment.query.first()
        body = {"student_id": enrollment.student_id, "course_id": enrollment.course_id}

    response = client.post("/api/v1/enrollments", json=body, headers=headers)

    assert response.status_code == 409
    assert response.json["error"]["message"] == "Student is already enrolled in this course"


def test_inactive_student_cannot_be_enrolled(app, client):
    headers = _admin_headers(app)
    with app.app_context():
        student = Student.query.filter_by(status="inactive").first()
        course = Course.query.first()
        body = {"student_id": student.id, "course_id": course.id}

    response = client.post("/api/v1/enrollments", json=body, headers=headers)

    assert response.status_code == 422
    assert response.json["error"]["message"] == "Inactive students cannot be enrolled"


def test_enrollment_creates_course_student_link(app, client):
    headers = _admin_headers(app)
    with app.app_context():
        student = Student.query.filter_by(first_name="Asha").one()
        course = Course.query.filter_by(code="CS301").one()
        body = {"student_id": student.id, "course_id": course.id}
        Enrollment.query.filter_by(**body).delete()
        db.session.commit()

    response = client.post("/api/v1/enrollments", json=body, headers=headers)

    assert response.status_code == 201
    assert response.json["data"]["student_id"] == body["student_id"]
    assert response.json["data"]["course_id"] == body["course_id"]
    assert response.json["data"]["enrolled_on"] == date.today().isoformat()


def test_unenroll_cascades_attendance_and_marks(app, client):
    headers = _admin_headers(app)
    with app.app_context():
        enrollment = Enrollment.query.filter(Enrollment.attendance.any()).first()
        if enrollment is None:
            enrollment = Enrollment.query.first()
            enrollment.attendance.append(
                Attendance(date=date.today(), status="present")
            )
            enrollment.marks.append(
                Mark(exam_type="internal_1", max_marks=25, obtained_marks=20)
            )
            db.session.commit()
        enrollment_id = enrollment.id
        attendance_count = Attendance.query.filter_by(enrollment_id=enrollment_id).count()
        marks_count = Mark.query.filter_by(enrollment_id=enrollment_id).count()
        assert attendance_count > 0 and marks_count > 0

    response = client.delete(
        f"/api/v1/enrollments/{enrollment_id}",
        headers=headers,
    )

    assert response.status_code == 200
    with app.app_context():
        assert db.session.get(Enrollment, enrollment_id) is None
        assert Attendance.query.filter_by(enrollment_id=enrollment_id).count() == 0
        assert Mark.query.filter_by(enrollment_id=enrollment_id).count() == 0
