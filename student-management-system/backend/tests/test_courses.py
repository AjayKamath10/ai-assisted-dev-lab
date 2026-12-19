from flask_jwt_extended import create_access_token

from app.extensions import db
from app.models import Course, Department, Enrollment, Student, User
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


def _course_body(app, **overrides):
    with app.app_context():
        department_id = Department.query.filter_by(code="CSE").one().id
    body = {
        "code": "CS401",
        "title": "Operating Systems",
        "credits": 4,
        "department_id": department_id,
        "semester": 4,
        "description": "Processes and memory management.",
    }
    return {**body, **overrides}


def test_course_list_supports_search_and_pagination(app, client):
    headers = _admin_headers(app)

    response = client.get(
        "/api/v1/courses?q=database&page=1&per_page=5",
        headers=headers,
    )

    assert response.status_code == 200
    assert len(response.json["data"]) == 1
    assert response.json["data"][0]["code"] == "CS302"
    assert response.json["meta"] == {
        "page": 1,
        "per_page": 5,
        "total": 1,
        "pages": 1,
    }


def test_create_course_duplicate_code_returns_conflict(app, client):
    headers = _admin_headers(app)

    response = client.post(
        "/api/v1/courses",
        json=_course_body(app, code="cs301"),
        headers=headers,
    )

    assert response.status_code == 409
    assert response.json["error"]["details"] == {
        "code": "Course code already exists"
    }


def test_create_and_update_course(app, client):
    headers = _admin_headers(app)
    body = _course_body(app)

    created = client.post("/api/v1/courses", json=body, headers=headers)
    course_id = created.json["data"]["id"]
    updated = client.put(
        f"/api/v1/courses/{course_id}",
        json={**body, "code": "CS402", "title": "Operating Systems II"},
        headers=headers,
    )

    assert created.status_code == 201
    assert created.json["data"]["enrollment_count"] == 0
    assert updated.status_code == 200
    assert updated.json["data"]["code"] == "CS401"
    assert updated.json["data"]["title"] == "Operating Systems II"


def test_delete_course_with_enrollments_returns_conflict(app, client):
    headers = _admin_headers(app)
    with app.app_context():
        course_id = Course.query.filter_by(code="CS301").one().id

    response = client.delete(f"/api/v1/courses/{course_id}", headers=headers)

    assert response.status_code == 409
    assert response.json["error"]["message"] == (
        "Cannot delete a course that has enrolled students"
    )


def test_delete_course_without_enrollments_succeeds(app, client):
    headers = _admin_headers(app)
    created = client.post("/api/v1/courses", json=_course_body(app), headers=headers)
    course_id = created.json["data"]["id"]

    response = client.delete(f"/api/v1/courses/{course_id}", headers=headers)

    assert response.status_code == 200
    with app.app_context():
        assert db.session.get(Course, course_id) is None


def test_course_detail_lists_enrolled_students(app, client):
    headers = _admin_headers(app)
    with app.app_context():
        course = Course.query.filter_by(code="CS301").one()
        course_id = course.id
        enrollment_count = len(course.enrollments)

    response = client.get(
        f"/api/v1/courses/{course_id}/students",
        headers=headers,
    )

    assert response.status_code == 200
    assert len(response.json["data"]) == enrollment_count
    assert all("enrollment_id" in row and "student" in row for row in response.json["data"])
