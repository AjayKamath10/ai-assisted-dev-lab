def success(data):
    return {"data": data}


def paginated(data, page, per_page, total, pages):
    return {
        "data": data,
        "meta": {
            "page": page,
            "per_page": per_page,
            "total": total,
            "pages": pages,
        },
    }
