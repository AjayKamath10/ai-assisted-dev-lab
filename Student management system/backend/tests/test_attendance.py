from datetime import date, timedelta

from app.models import Attendance
from app.services.attendance_service import compute_attendance_summary
from tests.conftest import auth_header


def test_attendance_upsert_avoids_duplicates_and_rejects_future_date(
    client, admin_token, make_student, make_course
):
    student = make_student()
    course = make_course()
    client.post(
        "/api/v1/enrollments",
        headers=auth_header(admin_token),
        json={"student_id": student.id, "course_id": course.id},
    )

    today_str = date.today().isoformat()
    first = client.put(
        "/api/v1/attendance",
        headers=auth_header(admin_token),
        json={
            "course_id": course.id,
            "date": today_str,
            "records": [{"student_id": student.id, "status": "present"}],
        },
    )
    assert first.status_code == 200
    assert first.get_json()["data"]["saved"] == 1

    second = client.put(
        "/api/v1/attendance",
        headers=auth_header(admin_token),
        json={
            "course_id": course.id,
            "date": today_str,
            "records": [{"student_id": student.id, "status": "absent"}],
        },
    )
    assert second.status_code == 200
    assert Attendance.query.count() == 1

    roster = client.get(
        f"/api/v1/attendance?course_id={course.id}&date={today_str}",
        headers=auth_header(admin_token),
    )
    assert roster.status_code == 200
    assert roster.get_json()["data"][0]["status"] == "absent"

    future_str = (date.today() + timedelta(days=2)).isoformat()
    future_resp = client.put(
        "/api/v1/attendance",
        headers=auth_header(admin_token),
        json={
            "course_id": course.id,
            "date": future_str,
            "records": [{"student_id": student.id, "status": "present"}],
        },
    )
    assert future_resp.status_code == 422


def test_compute_attendance_summary_handles_zero_and_low_threshold():
    assert compute_attendance_summary(0, 0) == (None, False)
    assert compute_attendance_summary(20, 17) == (85.0, False)
    assert compute_attendance_summary(10, 7) == (70.0, True)
    assert compute_attendance_summary(4, 3) == (75.0, False)
