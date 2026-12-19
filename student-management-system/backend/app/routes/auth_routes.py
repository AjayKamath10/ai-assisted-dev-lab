from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required

from app.schemas.auth_schema import ChangePasswordSchema, LoginSchema
from app.services.auth_service import authenticate, change_password, get_active_user
from app.utils.responses import success

auth_bp = Blueprint("auth", __name__)
login_schema = LoginSchema()
change_password_schema = ChangePasswordSchema()


@auth_bp.post("/login")
def login():
    credentials = login_schema.load(request.get_json())
    user = authenticate(**credentials)
    access_token = create_access_token(
        identity=str(user.id),
        additional_claims={"role": user.role},
    )
    return jsonify(
        success(
            {
                "access_token": access_token,
                "user": {
                    "id": user.id,
                    "email": user.email,
                    "role": user.role,
                    "name": user.display_name,
                },
            }
        )
    )


@auth_bp.get("/me")
@jwt_required()
def get_me():
    user = get_active_user(get_jwt_identity())
    return jsonify(
        success(
            {
                "id": user.id,
                "email": user.email,
                "role": user.role,
                "name": user.display_name,
                "student_id": user.student.id if user.student else None,
            }
        )
    )


@auth_bp.post("/change-password")
@jwt_required()
def update_password():
    values = change_password_schema.load(request.get_json())
    user = get_active_user(get_jwt_identity())
    change_password(user, **values)
    return jsonify(success({"message": "Password updated"}))
