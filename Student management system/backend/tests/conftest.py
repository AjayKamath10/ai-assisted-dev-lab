from datetime import date

import pytest
from werkzeug.security import generate_password_hash

from app import create_app
from app.config import TestConfig
from app.extensions import db
from app.models import Course, Department, Student, User


@pytest.fixture()
def app():
    application = create_app(TestConfig)
    with application.app_context():
        db.drop_all()
        db.create_all()
        yield application
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def departments(app):
    depts = [
        Department(code="CSE", name="Computer Science and Engineering"),
        Department(code="ECE", name="Electronics and Communication"),
    ]
    db.session.add_all(depts)
    db.session.commit()
    return depts


@pytest.fixture()
def admin_user(app):
    admin = User(
        email="admin@sms.test",
        password_hash=generate_password_hash("Admin@123"),
        role="admin",
        display_name="Admin",
        is_active=True,
    )
    db.session.add(admin)
    db.session.commit()
    return admin


def auth_header(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def admin_token(client, admin_user):
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@sms.test", "password": "Admin@123"},
    )
    assert resp.status_code == 200
    return resp.get_json()["data"]["access_token"]


@pytest.fixture()
def make_student(app, departments):
    counter = {"n": 0}

    def _create(
        roll_number=None,
        first_name="Asha",
        last_name="Rao",
        email=None,
        department_id=None,
        semester=3,
        status="active",
        password="Student@123",
    ):
        counter["n"] += 1
        idx = counter["n"]
        roll = roll_number or f"CS24{idx:02d}"
        mail = email or f"student{idx}@sms.test"
        dept_id = department_id or departments[0].id

        user = User(
            email=mail.lower(),
            password_hash=generate_password_hash(password),
            role="student",
            display_name=f"{first_name} {last_name}",
            is_active=(status == "active"),
        )
        db.session.add(user)
        db.session.flush()

        student = Student(
            user_id=user.id,
            roll_number=roll,
            first_name=first_name,
            last_name=last_name,
            dob=date(2005, 3, 14),
            gender="female",
            phone="9876543210",
            address="12 MG Road",
            department_id=dept_id,
            semester=semester,
            admission_year=2024,
            status=status,
        )
        db.session.add(student)
        db.session.commit()
        return student

    return _create


@pytest.fixture()
def make_course(app, departments):
    counter = {"n": 0}

    def _create(
        code=None,
        title="Data Structures",
        credits=4,
        semester=3,
        department_id=None,
        description="Core CS course",
    ):
        counter["n"] += 1
        idx = counter["n"]
        course = Course(
            code=code or f"CS{300 + idx}",
            title=title,
            credits=credits,
            semester=semester,
            department_id=department_id or departments[0].id,
            description=description,
        )
        db.session.add(course)
        db.session.commit()
        return course

    return _create


@pytest.fixture()
def student_user_and_token(client, make_student):
    student = make_student(
        roll_number="CS2490",
        first_name="Asha",
        last_name="Rao",
        email="asha.rao@sms.test",
    )
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": "asha.rao@sms.test", "password": "Student@123"},
    )
    assert resp.status_code == 200
    return student, resp.get_json()["data"]["access_token"]
