from datetime import date

from app.models import Attendance, Mark
from tests.conftest import auth_header


def test_duplicate_enrollment_returns_409(
    client, admin_token, make_student, make_course
):
    student = make_student()
    course = make_course()

    first = client.post(
        "/api/v1/enrollments",
        headers=auth_header(admin_token),
        json={"student_id": student.id, "course_id": course.id},
    )
    assert first.status_code == 201

    second = client.post(
        "/api/v1/enrollments",
        headers=auth_header(admin_token),
        json={"student_id": student.id, "course_id": course.id},
    )
    assert second.status_code == 409
    assert (
        second.get_json()["error"]["message"]
        == "Student is already enrolled in this course"
    )


def test_enroll_inactive_student_returns_422(
    client, admin_token, make_student, make_course
):
    inactive = make_student(status="inactive")
    course = make_course()

    resp = client.post(
        "/api/v1/enrollments",
        headers=auth_header(admin_token),
        json={"student_id": inactive.id, "course_id": course.id},
    )
    assert resp.status_code == 422
    assert (
        resp.get_json()["error"]["message"] == "Inactive students cannot be enrolled"
    )


def test_unenroll_cascades_attendance_and_marks(
    client, admin_token, make_student, make_course
):
    student = make_student()
    course = make_course()

    enr_resp = client.post(
        "/api/v1/enrollments",
        headers=auth_header(admin_token),
        json={"student_id": student.id, "course_id": course.id},
    )
    enrollment_id = enr_resp.get_json()["data"]["id"]

    client.put(
        "/api/v1/attendance",
        headers=auth_header(admin_token),
        json={
            "course_id": course.id,
            "date": date.today().isoformat(),
            "records": [{"student_id": student.id, "status": "present"}],
        },
    )
    client.put(
        "/api/v1/marks",
        headers=auth_header(admin_token),
        json={
            "course_id": course.id,
            "exam_type": "internal_1",
            "max_marks": 25,
            "records": [{"student_id": student.id, "obtained_marks": 20}],
        },
    )

    assert Attendance.query.filter_by(enrollment_id=enrollment_id).count() == 1
    assert Mark.query.filter_by(enrollment_id=enrollment_id).count() == 1

    del_resp = client.delete(
        f"/api/v1/enrollments/{enrollment_id}", headers=auth_header(admin_token)
    )
    assert del_resp.status_code == 200
    assert Attendance.query.filter_by(enrollment_id=enrollment_id).count() == 0
    assert Mark.query.filter_by(enrollment_id=enrollment_id).count() == 0
