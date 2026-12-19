from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models import Attendance, Department, Enrollment, Mark, Student, User
from seed import seed_database


def test_user_email_database_constraint_rejects_duplicate(app):
    with app.app_context():
        db.session.add_all(
            [
                User(
                    email="same@sms.test",
                    password_hash="hash",
                    role="admin",
                    display_name="First",
                ),
                User(
                    email="same@sms.test",
                    password_hash="hash",
                    role="admin",
                    display_name="Second",
                ),
            ]
        )

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
        else:
            raise AssertionError("duplicate user email was accepted")


def test_seed_creates_documented_demo_data(app):
    with app.app_context():
        counts = seed_database()

        assert counts["departments"] == 5
        assert counts["students"] == 30
        assert counts["courses"] == 10
        assert 84 <= counts["enrollments"] <= 140
        assert Department.query.count() == 5
        assert Student.query.filter_by(status="inactive").count() == 2
        assert Attendance.query.count() == counts["enrollments"] * 12
        assert Mark.query.filter_by(exam_type="internal_1").count() == counts["enrollments"]
        assert Mark.query.filter_by(exam_type="internal_2").count() >= counts["enrollments"] // 3
        assert any(
            Attendance.query.join(Enrollment)
            .filter(Enrollment.student_id == student.id, Attendance.status == "absent")
            .count()
            >= 5
            for student in Student.query.filter_by(status="active")
        )
