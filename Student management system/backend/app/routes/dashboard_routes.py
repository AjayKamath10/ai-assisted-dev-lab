from flask import Blueprint

from app.services import dashboard_service
from app.utils.responses import success
from app.utils.security import role_required

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/api/v1/dashboard")


@dashboard_bp.get("/stats")
@role_required("admin")
def get_stats():
    return success(dashboard_service.get_dashboard_stats())
