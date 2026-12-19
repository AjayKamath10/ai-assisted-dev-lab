from flask import Blueprint, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.schemas.auth_schema import ChangePasswordSchema, LoginSchema
from app.services import auth_service
from app.utils.errors import BadRequestError
from app.utils.responses import success

auth_bp = Blueprint("auth", __name__, url_prefix="/api/v1/auth")

_login_schema = LoginSchema()
_change_password_schema = ChangePasswordSchema()


def _get_json_body() -> dict:
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        raise BadRequestError("Request body must be a valid JSON object")
    return payload


@auth_bp.post("/login")
def login():
    data = _login_schema.load(_get_json_body())
    result = auth_service.login(data["email"], data["password"])
    return success(result)


@auth_bp.get("/me")
@jwt_required()
def me():
    user_id = int(get_jwt_identity())
    return success(auth_service.get_current_user(user_id))


@auth_bp.post("/change-password")
@jwt_required()
def change_password():
    user_id = int(get_jwt_identity())
    data = _change_password_schema.load(_get_json_body())
    result = auth_service.change_password(
        user_id, data["current_password"], data["new_password"]
    )
    return success(result)
