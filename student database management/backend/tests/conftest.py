import pytest
from werkzeug.security import generate_password_hash

from app import create_app
from app.extensions import db
from app.models.user import User


@pytest.fixture
def app():
    application = create_app(
        {
            "TESTING": True,
            "CORS_ORIGIN": "http://localhost:5173",
            "SECRET_KEY": "test-secret",
            "JWT_SECRET_KEY": "test-jwt-secret",
            "SQLALCHEMY_DATABASE_URI": "sqlite://",
        }
    )
    yield application
    with application.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def admin_user(app):
    with app.app_context():
        user = User(
            email="admin@sms.test",
            password_hash=generate_password_hash("Admin@123"),
            role="admin",
            display_name="Admin",
            is_active=True,
        )
        db.session.add(user)
        db.session.commit()
        return user.id
