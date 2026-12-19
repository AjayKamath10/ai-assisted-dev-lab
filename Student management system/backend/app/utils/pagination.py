import math

from app.utils.errors import BadRequestError


def parse_int_arg(
    args,
    name: str,
    default: int | None = None,
    min_val: int | None = None,
    max_val: int | None = None,
) -> int | None:
    raw = args.get(name)
    if raw is None or raw == "":
        return default
    try:
        value = int(raw)
    except (TypeError, ValueError) as exc:
        raise BadRequestError(f"Invalid integer for query parameter '{name}'") from exc
    if min_val is not None and value < min_val:
        raise BadRequestError(f"Query parameter '{name}' must be at least {min_val}")
    if max_val is not None and value > max_val:
        raise BadRequestError(f"Query parameter '{name}' must be at most {max_val}")
    return value


def parse_pagination_args(args) -> tuple[int, int]:
    page = parse_int_arg(args, "page", default=1, min_val=1)
    per_page = parse_int_arg(args, "per_page", default=10, min_val=1)
    if per_page > 50:
        per_page = 50
    return page, per_page


def paginate(query, page: int, per_page: int) -> tuple[list, dict]:
    total = query.count()
    pages = math.ceil(total / per_page) if total > 0 else 0
    items = query.offset((page - 1) * per_page).limit(per_page).all()
    meta = {
        "page": page,
        "per_page": per_page,
        "total": total,
        "pages": pages,
    }
    return items, meta
