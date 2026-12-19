from flask import Blueprint, Flask
from flask_jwt_extended import jwt_required

from app.config import Config
from app.extensions import cors, db, jwt
from app.routes.attendance_routes import attendance_bp
from app.routes.auth_routes import auth_bp
from app.routes.course_routes import course_bp
from app.routes.dashboard_routes import dashboard_bp
from app.routes.enrollment_routes import enrollment_bp
from app.routes.mark_routes import mark_bp
from app.routes.me_routes import me_bp
from app.routes.student_routes import student_bp
from app.services import course_service
from app.utils.errors import error_response, register_error_handlers
from app.utils.responses import success

core_bp = Blueprint("core", __name__, url_prefix="/api/v1")


@core_bp.get("/health")
def health():
    return success({"status": "ok"})


@core_bp.get("/departments")
@jwt_required()
def list_departments():
    return success(course_service.list_departments())


def _register_jwt_callbacks() -> None:
    @jwt.unauthorized_loader
    def _missing_token(_reason: str):
        return error_response("UNAUTHENTICATED", "Authentication required", 401)

    @jwt.invalid_token_loader
    def _invalid_token(_reason: str):
        return error_response("UNAUTHENTICATED", "Invalid authentication token", 401)

    @jwt.expired_token_loader
    def _expired_token(_jwt_header, _jwt_payload):
        return error_response(
            "UNAUTHENTICATED", "Session expired, please log in again", 401
        )

    @jwt.revoked_token_loader
    def _revoked_token(_jwt_header, _jwt_payload):
        return error_response("UNAUTHENTICATED", "Token has been revoked", 401)


def _register_blueprints(app: Flask) -> None:
    app.register_blueprint(core_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(course_bp)
    app.register_blueprint(enrollment_bp)
    app.register_blueprint(attendance_bp)
    app.register_blueprint(mark_bp)
    app.register_blueprint(me_bp)
    app.register_blueprint(dashboard_bp)


def create_app(config_class=Config) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    jwt.init_app(app)
    cors.init_app(app, origins=[app.config["CORS_ORIGIN"]])

    # Ensure all models are imported before create_all
    from app import models as _models  # noqa: F401

    _register_jwt_callbacks()
    _register_blueprints(app)
    register_error_handlers(app)

    with app.app_context():
        db.create_all()

    app.logger.info("Student Management System API initialized")
    return app
