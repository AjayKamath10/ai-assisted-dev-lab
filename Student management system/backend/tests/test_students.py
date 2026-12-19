from tests.conftest import auth_header


def _valid_student_payload(department_id: int, **overrides):
    payload = {
        "roll_number": "CS2450",
        "first_name": "Meera",
        "last_name": "Nair",
        "email": "meera.nair@sms.test",
        "dob": "2005-05-10",
        "gender": "female",
        "phone": "9876543210",
        "address": "42 Brigade Road",
        "department_id": department_id,
        "semester": 3,
        "admission_year": 2024,
    }
    payload.update(overrides)
    return payload


def test_create_student_valid_returns_201_with_temp_password(
    client, admin_token, departments
):
    resp = client.post(
        "/api/v1/students",
        headers=auth_header(admin_token),
        json=_valid_student_payload(departments[0].id),
    )
    assert resp.status_code == 201
    data = resp.get_json()["data"]
    assert data["roll_number"] == "CS2450"
    assert data["temp_password"]

    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": "meera.nair@sms.test", "password": data["temp_password"]},
    )
    assert login_resp.status_code == 200


def test_create_student_duplicate_roll_and_email_return_409(
    client, admin_token, departments, make_student
):
    make_student(roll_number="CS2451", email="dup@sms.test")

    dup_roll = client.post(
        "/api/v1/students",
        headers=auth_header(admin_token),
        json=_valid_student_payload(
            departments[0].id, roll_number="CS2451", email="other@sms.test"
        ),
    )
    assert dup_roll.status_code == 409
    assert "roll_number" in dup_roll.get_json()["error"]["details"]

    dup_email = client.post(
        "/api/v1/students",
        headers=auth_header(admin_token),
        json=_valid_student_payload(
            departments[0].id, roll_number="CS2452", email="dup@sms.test"
        ),
    )
    assert dup_email.status_code == 409
    assert "email" in dup_email.get_json()["error"]["details"]


def test_create_student_invalid_fields_returns_422(client, admin_token, departments):
    resp = client.post(
        "/api/v1/students",
        headers=auth_header(admin_token),
        json=_valid_student_payload(
            departments[0].id,
            roll_number="bad!",
            email="not-an-email",
            phone="12345",
            semester=12,
        ),
    )
    assert resp.status_code == 422
    details = resp.get_json()["error"]["details"]
    assert "roll_number" in details
    assert "email" in details
    assert "phone" in details
    assert "semester" in details


def test_list_students_pagination_and_search(client, admin_token, make_student):
    for i in range(12):
        make_student(
            roll_number=f"CS24{i + 10:02d}",
            first_name="Ananya" if i == 0 else f"Student{i}",
            last_name="Sharma",
            email=f"stu{i}@sms.test",
        )

    page1 = client.get(
        "/api/v1/students?page=1&per_page=10", headers=auth_header(admin_token)
    )
    assert page1.status_code == 200
    body = page1.get_json()
    assert len(body["data"]) == 10
    assert body["meta"] == {"page": 1, "per_page": 10, "total": 12, "pages": 2}

    search = client.get(
        "/api/v1/students?q=ana", headers=auth_header(admin_token)
    )
    assert search.status_code == 200
    assert len(search.get_json()["data"]) == 1
    assert search.get_json()["data"][0]["first_name"] == "Ananya"


def test_update_student_ignores_roll_number_and_updates_email(
    client, admin_token, departments, make_student
):
    student = make_student(roll_number="CS2488", email="old@sms.test")
    resp = client.put(
        f"/api/v1/students/{student.id}",
        headers=auth_header(admin_token),
        json=_valid_student_payload(
            departments[0].id,
            roll_number="ZZ9999",
            email="updated@sms.test",
            first_name="Asha",
            last_name="Updated",
        ),
    )
    assert resp.status_code == 200
    data = resp.get_json()["data"]
    assert data["roll_number"] == "CS2488"
    assert data["email"] == "updated@sms.test"


def test_deactivate_blocks_login_and_reactivate_restores_login(
    client, admin_token, make_student
):
    student = make_student(email="toggle@sms.test")

    deact = client.delete(
        f"/api/v1/students/{student.id}", headers=auth_header(admin_token)
    )
    assert deact.status_code == 200
    assert deact.get_json()["data"]["status"] == "inactive"

    blocked = client.post(
        "/api/v1/auth/login",
        json={"email": "toggle@sms.test", "password": "Student@123"},
    )
    assert blocked.status_code == 401

    react = client.post(
        f"/api/v1/students/{student.id}/reactivate", headers=auth_header(admin_token)
    )
    assert react.status_code == 200
    assert react.get_json()["data"]["status"] == "active"

    allowed = client.post(
        "/api/v1/auth/login",
        json={"email": "toggle@sms.test", "password": "Student@123"},
    )
    assert allowed.status_code == 200
