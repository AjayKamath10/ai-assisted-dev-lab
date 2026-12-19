def success_response(data):
    return {"data": data}


def error_response(code, message, details=None):
    error = {"code": code, "message": message}
    if details is not None:
        error["details"] = details
    return {"error": error}
