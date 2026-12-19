from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required

from app.services.dashboard_service import get_dashboard_stats
from app.utils.responses import success
from app.utils.security import role_required

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.get("/stats")
@jwt_required()
@role_required("admin")
def get_stats():
    return jsonify(success(get_dashboard_stats()))
