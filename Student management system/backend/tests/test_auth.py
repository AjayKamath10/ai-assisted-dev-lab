from tests.conftest import auth_header


def test_health_endpoint_returns_ok(client):
    resp = client.get("/api/v1/health")
    assert resp.status_code == 200
    assert resp.get_json() == {"data": {"status": "ok"}}


def test_login_success_returns_token_and_user(client, admin_user):
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@sms.test", "password": "Admin@123"},
    )
    assert resp.status_code == 200
    body = resp.get_json()["data"]
    assert "access_token" in body
    assert body["user"]["email"] == "admin@sms.test"
    assert body["user"]["role"] == "admin"
    assert "password_hash" not in body["user"]


def test_login_wrong_password_returns_401(client, admin_user):
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@sms.test", "password": "WrongPassword1"},
    )
    assert resp.status_code == 401
    err = resp.get_json()["error"]
    assert err["code"] == "UNAUTHENTICATED"
    assert err["message"] == "Invalid email or password"


def test_login_inactive_user_returns_401(client, make_student):
    make_student(email="inactive@sms.test", status="inactive")
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": "inactive@sms.test", "password": "Student@123"},
    )
    assert resp.status_code == 401
    assert resp.get_json()["error"]["message"] == "Invalid email or password"


def test_auth_me_returns_student_id_for_student(client, student_user_and_token):
    student, token = student_user_and_token
    resp = client.get("/api/v1/auth/me", headers=auth_header(token))
    assert resp.status_code == 200
    data = resp.get_json()["data"]
    assert data["student_id"] == student.id
    assert data["role"] == "student"


def test_change_password_success_and_wrong_current(client, student_user_and_token):
    _student, token = student_user_and_token

    bad = client.post(
        "/api/v1/auth/change-password",
        headers=auth_header(token),
        json={"current_password": "WrongPassword1", "new_password": "NewPassword1"},
    )
    assert bad.status_code == 422
    assert "current_password" in bad.get_json()["error"]["details"]

    ok = client.post(
        "/api/v1/auth/change-password",
        headers=auth_header(token),
        json={"current_password": "Student@123", "new_password": "NewPassword1"},
    )
    assert ok.status_code == 200

    old_login = client.post(
        "/api/v1/auth/login",
        json={"email": "asha.rao@sms.test", "password": "Student@123"},
    )
    assert old_login.status_code == 401

    new_login = client.post(
        "/api/v1/auth/login",
        json={"email": "asha.rao@sms.test", "password": "NewPassword1"},
    )
    assert new_login.status_code == 200
