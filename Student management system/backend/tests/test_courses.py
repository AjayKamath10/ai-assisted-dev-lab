from tests.conftest import auth_header


def test_create_course_valid_and_duplicate_code_returns_409(
    client, admin_token, departments
):
    payload = {
        "code": "CS301",
        "title": "Data Structures",
        "credits": 4,
        "department_id": departments[0].id,
        "semester": 3,
        "description": "Trees and graphs",
    }
    first = client.post(
        "/api/v1/courses", headers=auth_header(admin_token), json=payload
    )
    assert first.status_code == 201
    assert first.get_json()["data"]["code"] == "CS301"

    dup = client.post(
        "/api/v1/courses", headers=auth_header(admin_token), json=payload
    )
    assert dup.status_code == 409
    assert "code" in dup.get_json()["error"]["details"]


def test_delete_course_with_enrollments_returns_409_and_without_succeeds(
    client, admin_token, make_student, make_course
):
    student = make_student()
    course = make_course(code="CS305")
    empty_course = make_course(code="CS306")

    enroll = client.post(
        "/api/v1/enrollments",
        headers=auth_header(admin_token),
        json={"student_id": student.id, "course_id": course.id},
    )
    assert enroll.status_code == 201

    blocked = client.delete(
        f"/api/v1/courses/{course.id}", headers=auth_header(admin_token)
    )
    assert blocked.status_code == 409
    assert (
        blocked.get_json()["error"]["message"]
        == "Cannot delete a course that has enrolled students"
    )

    deleted = client.delete(
        f"/api/v1/courses/{empty_course.id}", headers=auth_header(admin_token)
    )
    assert deleted.status_code == 200
