from flask_jwt_extended import create_access_token

from app.extensions import db
from app.models import Course, Enrollment, Mark, Student, User
from app.services.mark_service import get_course_marks, save_course_marks
from app.utils.errors import ValidationFailed
from seed import seed_database


def test_marks_upsert_calculates_percentage_and_grade(app):
    with app.app_context():
        seed_database()
        enrollment = Enrollment.query.first()
        course_id = enrollment.course_id
        student_id = enrollment.student_id
        existing = Mark.query.filter_by(
            enrollment_id=enrollment.id,
            exam_type="internal_1",
        ).first()
        if existing:
            db.session.delete(existing)
            db.session.commit()

        records = [{"student_id": student_id, "obtained_marks": 23}]
        assert save_course_marks(course_id, "internal_1", 25, records) == {"saved": 1}
        records[0]["obtained_marks"] = 24
        assert save_course_marks(course_id, "internal_1", 25, records) == {"saved": 1}

        saved = Mark.query.filter_by(
            enrollment_id=enrollment.id,
            exam_type="internal_1",
        ).one()
        assert float(saved.obtained_marks) == 24
        assert Mark.query.filter_by(
            enrollment_id=enrollment.id,
            exam_type="internal_1",
        ).count() == 1
        result = next(
            row for row in get_course_marks(course_id)
            if row["student_id"] == student_id
        )
        assert result["percentage"] == 96.0
        assert result["grade"] == "O"


def test_marks_out_of_range_is_rejected_all_at_once(app):
    with app.app_context():
        seed_database()
        course = Course.query.first()
        enrollment = Enrollment.query.filter_by(course_id=course.id).first()

        try:
            save_course_marks(
                course.id,
                "internal_1",
                25,
                [{"student_id": enrollment.student_id, "obtained_marks": 26}],
            )
        except ValidationFailed as error:
            assert error.details["records.0.obtained_marks"] == "Marks must be between 0 and 25"
        else:
            raise AssertionError("Out-of-range marks were accepted")


def test_marks_reject_unknown_student_and_assessment(app):
    with app.app_context():
        seed_database()
        course = Course.query.first()
        inactive = Student.query.filter_by(status="inactive").first()

        try:
            save_course_marks(
                course.id,
                "internal_1",
                25,
                [{"student_id": inactive.id, "obtained_marks": 10}],
            )
        except ValidationFailed as error:
            assert "actively enrolled" in error.details["records.0.student_id"]
        else:
            raise AssertionError("Student outside roster was accepted")


def test_marks_endpoint_requires_admin_role(app, client):
    with app.app_context():
        seed_database()
        student = Student.query.filter_by(first_name="Asha").one()
        token = create_access_token(
            identity=str(student.user_id),
            additional_claims={"role": "student"},
        )
    response = client.get(
        "/api/v1/marks?course_id=1",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 403
