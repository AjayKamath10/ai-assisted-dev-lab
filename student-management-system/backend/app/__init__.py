from pathlib import Path

from dotenv import load_dotenv
from flask import Flask
from flask_cors import CORS

from app.extensions import db, jwt
from app.routes.auth_routes import auth_bp
from app.routes.attendance_routes import attendance_bp
from app.routes.course_routes import course_bp
from app.routes.dashboard_routes import dashboard_bp
from app.routes.department_routes import department_bp
from app.routes.enrollment_routes import enrollment_bp
from app.routes.health_routes import health_bp
from app.routes.mark_routes import mark_bp
from app.routes.me_routes import me_bp
from app.routes.student_routes import student_bp
from app.utils.errors import register_error_handlers
from app.utils.security import register_jwt_error_handlers


def create_app(config_object=None):
    load_dotenv(Path(__file__).resolve().parents[1] / ".env")

    app = Flask(__name__)
    if config_object is None:
        from app.config import Config

        config_object = Config
    app.config.from_object(config_object)

    if not app.config.get("TESTING") and not all(
        (app.config.get("SECRET_KEY"), app.config.get("JWT_SECRET_KEY"))
    ):
        raise RuntimeError("Set SECRET_KEY and JWT_SECRET_KEY in backend/.env")

    db.init_app(app)
    jwt.init_app(app)
    register_jwt_error_handlers(jwt)
    CORS(app, resources={r"/api/v1/*": {"origins": [app.config["CORS_ORIGIN"]]}})

    app.register_blueprint(auth_bp, url_prefix="/api/v1/auth")
    app.register_blueprint(attendance_bp, url_prefix="/api/v1/attendance")
    app.register_blueprint(mark_bp, url_prefix="/api/v1/marks")
    app.register_blueprint(health_bp, url_prefix="/api/v1")
    app.register_blueprint(department_bp, url_prefix="/api/v1/departments")
    app.register_blueprint(course_bp, url_prefix="/api/v1/courses")
    app.register_blueprint(enrollment_bp, url_prefix="/api/v1/enrollments")
    app.register_blueprint(student_bp, url_prefix="/api/v1/students")
    app.register_blueprint(dashboard_bp, url_prefix="/api/v1/dashboard")
    app.register_blueprint(me_bp, url_prefix="/api/v1/me")
    register_error_handlers(app)

    with app.app_context():
        db.create_all()

    app.logger.info("Student Management System API initialized")
    return app
