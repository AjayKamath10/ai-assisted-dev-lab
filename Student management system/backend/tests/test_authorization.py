from tests.conftest import auth_header


def test_protected_route_without_token_returns_401(client):
    resp = client.get("/api/v1/students")
    assert resp.status_code == 401
    assert resp.get_json()["error"]["code"] == "UNAUTHENTICATED"


def test_student_calling_admin_routes_returns_403(
    client, student_user_and_token, make_student
):
    _student, student_token = student_user_and_token
    other = make_student(roll_number="CS2499", email="other@sms.test")

    for path in (
        "/api/v1/students",
        f"/api/v1/students/{other.id}",
        "/api/v1/courses",
        "/api/v1/dashboard/stats",
    ):
        resp = client.get(path, headers=auth_header(student_token))
        assert resp.status_code == 403
        assert resp.get_json()["error"]["code"] == "FORBIDDEN"


def test_admin_calling_me_routes_returns_403(client, admin_token):
    resp = client.get("/api/v1/me/profile", headers=auth_header(admin_token))
    assert resp.status_code == 403
    assert resp.get_json()["error"]["code"] == "FORBIDDEN"


def test_student_me_endpoints_return_own_data_and_dashboard_stats(
    client, admin_token, student_user_and_token, make_course
):
    student, student_token = student_user_and_token
    course = make_course(code="CS399")

    client.post(
        "/api/v1/enrollments",
        headers=auth_header(admin_token),
        json={"student_id": student.id, "course_id": course.id},
    )

    profile = client.get("/api/v1/me/profile", headers=auth_header(student_token))
    assert profile.status_code == 200
    assert profile.get_json()["data"]["id"] == student.id

    courses = client.get("/api/v1/me/courses", headers=auth_header(student_token))
    assert courses.status_code == 200
    assert len(courses.get_json()["data"]) == 1

    att = client.get("/api/v1/me/attendance", headers=auth_header(student_token))
    assert att.status_code == 200
    assert att.get_json()["data"][0]["classes_held"] == 0
    assert att.get_json()["data"][0]["percentage"] is None

    marks = client.get("/api/v1/me/marks", headers=auth_header(student_token))
    assert marks.status_code == 200
    assert marks.get_json()["data"][0]["grade"] is None

    stats = client.get("/api/v1/dashboard/stats", headers=auth_header(admin_token))
    assert stats.status_code == 200
    data = stats.get_json()["data"]
    assert data["total_students"] == 1
    assert data["total_courses"] == 1
    assert data["total_enrollments"] == 1
    assert data["total_departments"] == 2
