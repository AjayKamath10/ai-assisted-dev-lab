from app.models.department import Department


def list_departments():
    """Return departments ordered by code."""
    return Department.query.order_by(Department.code).all()
