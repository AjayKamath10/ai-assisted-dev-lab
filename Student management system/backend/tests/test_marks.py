from app.services.mark_service import calculate_grade, compute_marks_summary
from tests.conftest import auth_header


def test_marks_out_of_range_rejected_with_indexed_details(
    client, admin_token, make_student, make_course
):
    student = make_student()
    course = make_course()
    client.post(
        "/api/v1/enrollments",
        headers=auth_header(admin_token),
        json={"student_id": student.id, "course_id": course.id},
    )

    resp = client.put(
        "/api/v1/marks",
        headers=auth_header(admin_token),
        json={
            "course_id": course.id,
            "exam_type": "internal_1",
            "max_marks": 25,
            "records": [{"student_id": student.id, "obtained_marks": 30}],
        },
    )
    assert resp.status_code == 422
    details = resp.get_json()["error"]["details"]
    assert "records.0.obtained_marks" in details


def test_marks_save_and_grade_computation_including_no_marks(
    client, admin_token, make_student, make_course
):
    student = make_student()
    course = make_course()
    client.post(
        "/api/v1/enrollments",
        headers=auth_header(admin_token),
        json={"student_id": student.id, "course_id": course.id},
    )

    # Before any marks are entered
    empty = client.get(
        f"/api/v1/marks?course_id={course.id}", headers=auth_header(admin_token)
    )
    assert empty.status_code == 200
    row = empty.get_json()["data"][0]
    assert row["percentage"] is None
    assert row["grade"] is None

    # Save internal_1: 21 / 25 = 84.0% -> A+
    saved = client.put(
        "/api/v1/marks",
        headers=auth_header(admin_token),
        json={
            "course_id": course.id,
            "exam_type": "internal_1",
            "max_marks": 25,
            "records": [{"student_id": student.id, "obtained_marks": 21}],
        },
    )
    assert saved.status_code == 200

    loaded = client.get(
        f"/api/v1/marks?course_id={course.id}", headers=auth_header(admin_token)
    )
    row = loaded.get_json()["data"][0]
    assert row["percentage"] == 84.0
    assert row["grade"] == "A+"


def test_calculate_grade_scale_boundaries():
    assert calculate_grade(None) == (None, None)
    assert calculate_grade(95.0) == ("O", 10)
    assert calculate_grade(80.0) == ("A+", 9)
    assert calculate_grade(70.0) == ("A", 8)
    assert calculate_grade(60.0) == ("B+", 7)
    assert calculate_grade(50.0) == ("B", 6)
    assert calculate_grade(40.0) == ("C", 5)
    assert calculate_grade(39.9) == ("F", 0)
    assert compute_marks_summary([])[1:] == (None, None, None)
