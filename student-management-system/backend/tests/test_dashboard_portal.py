from flask_jwt_extended import create_access_token

from app.extensions import db
from app.models import Student, User
from seed import seed_database


def _token(app, user_id, role):
    with app.app_context():
        return create_access_token(
            identity=str(user_id),
            additional_claims={"role": role},
        )


def test_dashboard_stats_counts_active_students_and_recent_records(app, client):
    with app.app_context():
        seed_database()
        admin_id = User.query.filter_by(role="admin").one().id
    headers = {"Authorization": f"Bearer {_token(app, admin_id, 'admin')}"}

    response = client.get("/api/v1/dashboard/stats", headers=headers)

    assert response.status_code == 200
    assert response.json["data"]["total_students"] == 28
    assert response.json["data"]["total_courses"] == 10
    assert response.json["data"]["total_departments"] == 5
    assert len(response.json["data"]["students_by_department"]) == 5
    assert len(response.json["data"]["recent_students"]) == 5


def test_student_portal_reads_own_records_from_token_only(app, client):
    with app.app_context():
        seed_database()
        student = Student.query.filter_by(first_name="Asha").one()
        student_user_id = student.user_id
    headers = {"Authorization": f"Bearer {_token(app, student_user_id, 'student')}"}

    profile = client.get("/api/v1/me/profile", headers=headers)
    courses = client.get("/api/v1/me/courses", headers=headers)
    attendance = client.get("/api/v1/me/attendance", headers=headers)
    marks = client.get("/api/v1/me/marks", headers=headers)

    assert profile.status_code == 200
    assert profile.json["data"]["id"] == student.id
    assert courses.status_code == attendance.status_code == marks.status_code == 200
    assert len(courses.json["data"]) > 0
    assert len(attendance.json["data"]) == len(courses.json["data"])
    assert len(marks.json["data"]) == len(courses.json["data"])


def test_admin_cannot_use_student_portal(app, client):
    with app.app_context():
        seed_database()
        admin_id = User.query.filter_by(role="admin").one().id
    headers = {"Authorization": f"Bearer {_token(app, admin_id, 'admin')}"}

    response = client.get("/api/v1/me/profile", headers=headers)

    assert response.status_code == 403
