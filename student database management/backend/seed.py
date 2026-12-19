from werkzeug.security import generate_password_hash

from app import create_app
from app.extensions import db
from app.models.user import User


app = create_app()


def seed_admin():
    """Reset the local demo database and create its initial admin account."""
    db.drop_all()
    db.create_all()
    admin = User(
        email="admin@sms.test",
        password_hash=generate_password_hash("Admin@123"),
        role="admin",
        display_name="Admin",
        is_active=True,
    )
    db.session.add(admin)
    db.session.commit()


if __name__ == "__main__":
    with app.app_context():
        seed_admin()
