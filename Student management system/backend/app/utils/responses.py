from datetime import datetime, timezone

from flask import jsonify


def success(data, status_code: int = 200):
    return jsonify({"data": data}), status_code


def paginated(items: list, meta: dict, status_code: int = 200):
    return jsonify({"data": items, "meta": meta}), status_code


def format_iso_utc(dt: datetime | None) -> str | None:
    if dt is None:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    else:
        dt = dt.astimezone(timezone.utc)
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")
