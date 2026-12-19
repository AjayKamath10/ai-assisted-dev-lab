from flask_jwt_extended import create_access_token

from app.extensions import db
from app.models import Department


def _auth_headers(app):
    with app.app_context():
        token = create_access_token(identity="1")
    return {"Authorization": f"Bearer {token}"}


def test_departments_returns_sorted_departments_for_authenticated_user(app, client):
    with app.app_context():
        db.session.add_all(
            [
                Department(code="ISE", name="Information Science"),
                Department(code="CSE", name="Computer Science"),
            ]
        )
        db.session.commit()

    response = client.get("/api/v1/departments", headers=_auth_headers(app))

    assert response.status_code == 200
    assert response.json["data"] == [
        {"id": 2, "code": "CSE", "name": "Computer Science"},
        {"id": 1, "code": "ISE", "name": "Information Science"},
    ]


def test_departments_requires_authentication(client):
    response = client.get("/api/v1/departments")

    assert response.status_code == 401
