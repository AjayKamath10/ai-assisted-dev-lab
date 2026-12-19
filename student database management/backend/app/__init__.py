import os

from flask import Flask
from flask_cors import CORS

from app.config import Config
from app.extensions import db, jwt
from app.models.user import User  # noqa: F401
from app.routes.auth_routes import auth_bp
from app.routes.health_routes import health_bp
from app.utils.errors import register_error_handlers


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    if not app.config["SECRET_KEY"] or not app.config["JWT_SECRET_KEY"]:
        raise RuntimeError("Set SECRET_KEY and JWT_SECRET_KEY in the backend environment.")

    os.makedirs(app.instance_path, exist_ok=True)
    db.init_app(app)
    jwt.init_app(app)
    CORS(app, resources={r"/api/*": {"origins": [app.config["CORS_ORIGIN"]]}})
    app.register_blueprint(auth_bp)
    app.register_blueprint(health_bp)
    register_error_handlers(app)

    with app.app_context():
        db.create_all()

    return app
