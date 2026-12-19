from datetime import date, timedelta

from flask_jwt_extended import create_access_token
from marshmallow import ValidationError

from app.extensions import db
from app.models import Attendance, Course, Enrollment, Student, User
from app.schemas.attendance_schema import AttendanceSaveSchema
from app.services.attendance_service import get_roster, save_attendance
from seed import seed_database


def _admin_context(app):
    with app.app_context():
        seed_database()
        admin_id = User.query.filter_by(role="admin").one().id
        token = create_access_token(
            identity=str(admin_id),
            additional_claims={"role": "admin"},
        )
    return {"Authorization": f"Bearer {token}"}


def test_future_attendance_date_rejected_by_schema():
    schema = AttendanceSaveSchema()

    try:
        schema.load(
            {
                "course_id": 1,
                "date": (date.today() + timedelta(days=1)).isoformat(),
                "records": [],
            }
        )
    except ValidationError as error:
        assert "date" in error.messages
    else:
        raise AssertionError("Future attendance date was accepted")


def test_save_attendance_upserts_without_duplicate_rows(app):
    with app.app_context():
        seed_database()
        enrollment = Enrollment.query.first()
        course_id = enrollment.course_id
        student_id = enrollment.student_id
        attendance_date = date.today() - timedelta(days=1)
        records = [{"student_id": student_id, "status": "present"}]

        assert save_attendance(course_id, attendance_date, records) == {"saved": 1}
        records[0]["status"] = "absent"
        assert save_attendance(course_id, attendance_date, records) == {"saved": 1}
        saved = Attendance.query.filter_by(
            enrollment_id=enrollment.id,
            date=attendance_date,
        ).one()
        assert saved.status == "absent"
        assert Attendance.query.filter_by(
            enrollment_id=enrollment.id,
            date=attendance_date,
        ).count() == 1


def test_attendance_roster_contains_saved_status(app):
    with app.app_context():
        seed_database()
        enrollment = Enrollment.query.first()
        saved = Attendance.query.filter_by(enrollment_id=enrollment.id).first()
        roster = get_roster(enrollment.course_id, saved.date)

        item = next(row for row in roster if row["student_id"] == enrollment.student_id)
        assert item["status"] == saved.status


def test_future_and_unenrolled_attendance_rejected(app):
    with app.app_context():
        seed_database()
        course = Course.query.first()
        inactive_student = Student.query.filter_by(status="inactive").first()
        future_error = None
        try:
            save_attendance(
                course.id,
                date.today() + timedelta(days=1),
                [],
            )
        except Exception as error:
            future_error = error
        assert future_error is not None
        try:
            save_attendance(
                course.id,
                date.today(),
                [{"student_id": inactive_student.id, "status": "present"}],
            )
        except Exception as error:
            assert "actively enrolled" in str(error.details)
        else:
            raise AssertionError("Unenrolled student attendance was accepted")


def test_attendance_endpoint_requires_admin_role(app, client):
    with app.app_context():
        seed_database()
        student = Student.query.filter_by(first_name="Asha").one()
        token = create_access_token(
            identity=str(student.user_id),
            additional_claims={"role": "student"},
        )

    response = client.get(
        f"/api/v1/attendance?course_id=1&date={date.today().isoformat()}",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 403
