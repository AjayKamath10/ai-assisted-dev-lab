from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required

from app.services.department_service import list_departments
from app.utils.responses import success

department_bp = Blueprint("departments", __name__)


@department_bp.get("")
@jwt_required()
def get_departments():
    departments = list_departments()
    data = [
        {"id": item.id, "code": item.code, "name": item.name}
        for item in departments
    ]
    return jsonify(success(data))
