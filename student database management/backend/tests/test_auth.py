from app.extensions import db
from app.models.user import User


def test_login_valid_credentials_returns_token_and_user(client, admin_user):
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "ADMIN@sms.test ", "password": "Admin@123"},
    )

    assert response.status_code == 200
    data = response.get_json()["data"]
    assert data["access_token"]
    assert data["user"] == {
        "id": admin_user,
        "email": "admin@sms.test",
        "role": "admin",
        "name": "Admin",
    }


def test_login_wrong_email_and_password_use_same_response(client, admin_user):
    wrong_email = client.post(
        "/api/v1/auth/login",
        json={"email": "missing@sms.test", "password": "Admin@123"},
    )
    wrong_password = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@sms.test", "password": "incorrect"},
    )

    assert wrong_email.status_code == wrong_password.status_code == 401
    assert wrong_email.get_json() == wrong_password.get_json()
    assert wrong_email.get_json()["error"]["message"] == "Invalid email or password"


def test_login_inactive_user_uses_standard_invalid_response(client, admin_user, app):
    with app.app_context():
        user = db.session.get(User, admin_user)
        user.is_active = False
        db.session.commit()

    response = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@sms.test", "password": "Admin@123"},
    )

    assert response.status_code == 401
    assert response.get_json()["error"]["message"] == "Invalid email or password"


def test_login_missing_fields_returns_validation_details(client):
    response = client.post("/api/v1/auth/login", json={})

    assert response.status_code == 422
    assert response.get_json()["error"]["code"] == "VALIDATION_ERROR"
    assert set(response.get_json()["error"]["details"]) == {"email", "password"}


def test_login_malformed_json_returns_bad_request(client):
    response = client.post(
        "/api/v1/auth/login",
        data="{invalid json",
        content_type="application/json",
    )

    assert response.status_code == 400
    assert response.get_json()["error"]["code"] == "BAD_REQUEST"
