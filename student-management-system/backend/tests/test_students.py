from flask_jwt_extended import create_access_token
from werkzeug.security import check_password_hash

from app.extensions import db
from app.models import Student, User
from seed import seed_database


def _token(app, user_id, role):
    with app.app_context():
        return create_access_token(
            identity=str(user_id),
            additional_claims={"role": role},
        )


def test_admin_student_list_paginates_ten_records(app, client):
    with app.app_context():
        seed_database()
        admin_id = User.query.filter_by(role="admin").one().id
    token = _token(app, admin_id, "admin")

    response = client.get(
        "/api/v1/students?page=1&per_page=10",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert len(response.json["data"]) == 10
    assert response.json["meta"] == {
        "page": 1,
        "per_page": 10,
        "total": 30,
        "pages": 3,
    }


def test_student_search_matches_email_without_case(app, client):
    with app.app_context():
        seed_database()
        admin_id = User.query.filter_by(role="admin").one().id
    token = _token(app, admin_id, "admin")

    response = client.get(
        "/api/v1/students?q=ASHA.RAO%40SMS.TEST",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert len(response.json["data"]) == 1
    assert response.json["data"][0]["email"] == "asha.rao@sms.test"


def test_student_filters_combine_with_search(app, client):
    with app.app_context():
        seed_database()
        admin_id = User.query.filter_by(role="admin").one().id
    token = _token(app, admin_id, "admin")

    response = client.get(
        "/api/v1/students?q=asha&department_id=1&semester=1&status=active",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert len(response.json["data"]) == 1
    assert response.json["data"][0]["first_name"] == "Asha"


def test_student_filters_reject_invalid_page_value(app, client):
    with app.app_context():
        admin_id = User(
            email="admin@sms.test",
            password_hash="hash",
            role="admin",
            display_name="Admin",
        )
        db.session.add(admin_id)
        db.session.commit()
        user_id = admin_id.id
    token = _token(app, user_id, "admin")

    response = client.get(
        "/api/v1/students?page=invalid",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 400
    assert response.json["error"]["code"] == "BAD_REQUEST"


def test_student_cannot_read_admin_student_record(app, client):
    with app.app_context():
        seed_database()
        student = Student.query.filter_by(first_name="Asha").one()
        student_user_id = student.user_id
        other_student_id = Student.query.filter_by(first_name="Ravi").one().id
    token = _token(app, student_user_id, "student")

    response = client.get(
        f"/api/v1/students/{other_student_id}",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 403
    assert response.json["error"]["code"] == "FORBIDDEN"


def _admin_context(app):
    with app.app_context():
        seed_database()
        admin_id = User.query.filter_by(role="admin").one().id
    return {"Authorization": f"Bearer {_token(app, admin_id, 'admin')}"}


def _student_body(**overrides):
    body = {
        "roll_number": "ZZ9999",
        "first_name": "Asha",
        "last_name": "Rao",
        "email": "new.student@sms.test",
        "dob": "2004-01-01",
        "gender": "female",
        "phone": "9876543210",
        "address": "Campus Road",
        "department_id": 1,
        "semester": 3,
        "admission_year": 2024,
    }
    return {**body, **overrides}


def test_create_student_returns_one_time_password_and_creates_account(app, client):
    headers = _admin_context(app)

    response = client.post(
        "/api/v1/students",
        json=_student_body(),
        headers=headers,
    )

    assert response.status_code == 201
    student_data = response.json["data"]
    assert student_data["roll_number"] == "ZZ9999"
    assert student_data["email"] == "new.student@sms.test"
    temporary_password = student_data["temp_password"]
    assert any(character.isalpha() for character in temporary_password)
    assert any(character.isdigit() for character in temporary_password)
    with app.app_context():
        user = User.query.filter_by(email="new.student@sms.test").one()
        assert user.role == "student"
        assert check_password_hash(user.password_hash, temporary_password)
        assert "password_hash" not in student_data


def test_create_student_duplicate_roll_returns_field_conflict(app, client):
    headers = _admin_context(app)

    response = client.post(
        "/api/v1/students",
        json=_student_body(roll_number="CS2401"),
        headers=headers,
    )

    assert response.status_code == 409
    assert response.json["error"]["details"] == {
        "roll_number": "Roll number already exists"
    }


def test_create_student_duplicate_email_returns_field_conflict(app, client):
    headers = _admin_context(app)

    response = client.post(
        "/api/v1/students",
        json=_student_body(email="ASHA.RAO@SMS.TEST"),
        headers=headers,
    )

    assert response.status_code == 409
    assert response.json["error"]["details"] == {"email": "Email already exists"}


def test_create_student_invalid_fields_return_validation_details(app, client):
    headers = _admin_context(app)

    response = client.post(
        "/api/v1/students",
        json=_student_body(
            roll_number="bad",
            first_name="",
            dob="2015-01-01",
            phone="123",
            semester=9,
        ),
        headers=headers,
    )

    assert response.status_code == 422
    assert response.json["error"]["details"] == {
        "roll_number": "Roll number must be 6-15 characters (A-Z, 0-9)",
        "first_name": "Enter a valid name",
        "dob": "Date of birth must give an age between 16 and 60",
        "phone": "Enter a 10-digit mobile number",
        "semester": "Semester must be between 1 and 8",
    }


def test_update_student_keeps_roll_and_updates_login_email(app, client):
    headers = _admin_context(app)
    with app.app_context():
        student = Student.query.filter_by(first_name="Asha").one()
        student_id = student.id
        original_roll = student.roll_number
    body = _student_body(roll_number=original_roll, email="asha.updated@sms.test")
    body.pop("roll_number")

    response = client.put(
        f"/api/v1/students/{student_id}",
        json=body,
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json["data"]["roll_number"] == original_roll
    assert response.json["data"]["email"] == "asha.updated@sms.test"
    with app.app_context():
        student = db.session.get(Student, student_id)
        assert student.user.email == "asha.updated@sms.test"


def test_update_student_rejects_roll_number_change(app, client):
    headers = _admin_context(app)
    with app.app_context():
        student_id = Student.query.filter_by(first_name="Asha").one().id

    response = client.put(
        f"/api/v1/students/{student_id}",
        json=_student_body(roll_number="AB1234"),
        headers=headers,
    )

    assert response.status_code == 422
    assert response.json["error"]["details"]["roll_number"] == "Unknown field."


def test_deactivate_and_reactivate_student_toggle_login(app, client):
    headers = _admin_context(app)
    with app.app_context():
        student = Student.query.filter_by(first_name="Asha").one()
        student_id = student.id
        email = student.user.email

    deactivated = client.delete(f"/api/v1/students/{student_id}", headers=headers)
    login_after_deactivation = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "Student@123"},
    )
    reactivated = client.post(
        f"/api/v1/students/{student_id}/reactivate",
        headers=headers,
    )
    login_after_reactivation = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "Student@123"},
    )

    assert deactivated.status_code == 200
    assert deactivated.json["data"]["status"] == "inactive"
    assert login_after_deactivation.status_code == 401
    assert reactivated.status_code == 200
    assert reactivated.json["data"]["status"] == "active"
    assert login_after_reactivation.status_code == 200


def test_student_create_route_requires_admin(client):
    response = client.post("/api/v1/students", json=_student_body())

    assert response.status_code == 401
