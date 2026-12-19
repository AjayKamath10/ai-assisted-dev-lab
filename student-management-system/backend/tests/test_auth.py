from datetime import timedelta

from flask_jwt_extended import create_access_token
from werkzeug.security import generate_password_hash

from app.extensions import db
from app.models import User


def _create_user(app, email="admin@sms.test", password="Admin@123", is_active=True):
    with app.app_context():
        user = User(
            email=email,
            password_hash=generate_password_hash(password),
            role="admin",
            display_name="Admin",
            is_active=is_active,
        )
        db.session.add(user)
        db.session.commit()
        return user.id


def _login(client, email="admin@sms.test", password="Admin@123"):
    return client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )


def test_login_returns_access_token_for_active_user(app, client):
    _create_user(app)

    response = _login(client)

    assert response.status_code == 200
    assert response.json["data"]["user"] == {
        "id": 1,
        "email": "admin@sms.test",
        "role": "admin",
        "name": "Admin",
    }
    assert response.json["data"]["access_token"]


def test_login_uses_same_message_for_unknown_email_and_wrong_password(app, client):
    _create_user(app)

    unknown_email = _login(client, email="unknown@sms.test")
    wrong_password = _login(client, password="WrongPass1")

    assert unknown_email.status_code == wrong_password.status_code == 401
    assert unknown_email.json == wrong_password.json
    assert unknown_email.json["error"]["message"] == "Invalid email or password"


def test_inactive_user_cannot_login(app, client):
    _create_user(app, is_active=False)

    response = _login(client)

    assert response.status_code == 401
    assert response.json["error"]["message"] == "Invalid email or password"


def test_get_me_returns_current_user(app, client):
    user_id = _create_user(app)
    with app.app_context():
        token = create_access_token(identity=str(user_id), additional_claims={"role": "admin"})

    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json["data"] == {
        "id": user_id,
        "email": "admin@sms.test",
        "role": "admin",
        "name": "Admin",
        "student_id": None,
    }


def test_expired_token_returns_session_expired_message(app, client):
    user_id = _create_user(app)
    with app.app_context():
        token = create_access_token(
            identity=str(user_id),
            expires_delta=timedelta(seconds=-1),
        )

    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401
    assert response.json["error"]["message"] == "Session expired, please log in again"


def test_change_password_validates_current_password_and_replaces_it(app, client):
    user_id = _create_user(app)
    with app.app_context():
        token = create_access_token(identity=str(user_id), additional_claims={"role": "admin"})
    headers = {"Authorization": f"Bearer {token}"}

    wrong_current = client.post(
        "/api/v1/auth/change-password",
        json={"current_password": "WrongPass1", "new_password": "NewPass123"},
        headers=headers,
    )
    assert wrong_current.status_code == 422
    assert wrong_current.json["error"]["details"] == {
        "current_password": "Current password is incorrect"
    }

    updated = client.post(
        "/api/v1/auth/change-password",
        json={"current_password": "Admin@123", "new_password": "NewPass123"},
        headers=headers,
    )
    assert updated.status_code == 200
    assert updated.json["data"]["message"] == "Password updated"

    assert _login(client).status_code == 401
    assert _login(client, password="NewPass123").status_code == 200


def test_change_password_rejects_new_password_without_required_format(app, client):
    user_id = _create_user(app)
    with app.app_context():
        token = create_access_token(identity=str(user_id), additional_claims={"role": "admin"})

    response = client.post(
        "/api/v1/auth/change-password",
        json={"current_password": "Admin@123", "new_password": "short"},
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 422
    assert response.json["error"]["details"]["new_password"] == (
        "Password must be 8+ characters with a letter and a number"
    )
