from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token

from app.schemas.auth_schema import LoginSchema
from app.services.auth_service import authenticate_user
from app.utils.responses import error_response, success_response


auth_bp = Blueprint("auth", __name__, url_prefix="/api/v1/auth")


@auth_bp.post("/login")
def login():
    credentials = LoginSchema().load(request.get_json())
    user = authenticate_user(credentials["email"], credentials["password"])
    if user is None:
        return (
            jsonify(error_response("UNAUTHENTICATED", "Invalid email or password")),
            401,
        )

    token = create_access_token(
        identity=str(user.id),
        additional_claims={"role": user.role},
    )
    return jsonify(
        success_response(
            {
                "access_token": token,
                "user": {
                    "id": user.id,
                    "email": user.email,
                    "role": user.role,
                    "name": user.display_name,
                },
            }
        )
    )
