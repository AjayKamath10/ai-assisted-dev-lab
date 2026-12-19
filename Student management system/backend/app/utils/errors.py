from flask import jsonify
from marshmallow import ValidationError
from werkzeug.exceptions import BadRequest, MethodNotAllowed, NotFound


class AppError(Exception):
    status_code = 500
    code = "SERVER_ERROR"

    def __init__(self, message: str, details: dict | None = None):
        super().__init__(message)
        self.message = message
        self.details = details


class BadRequestError(AppError):
    status_code = 400
    code = "BAD_REQUEST"


class UnauthenticatedError(AppError):
    status_code = 401
    code = "UNAUTHENTICATED"


class ForbiddenError(AppError):
    status_code = 403
    code = "FORBIDDEN"


class NotFoundError(AppError):
    status_code = 404
    code = "NOT_FOUND"


class ConflictError(AppError):
    status_code = 409
    code = "CONFLICT"


class ValidationFailed(AppError):
    status_code = 422
    code = "VALIDATION_ERROR"


def error_response(
    code: str,
    message: str,
    status_code: int,
    details: dict | None = None,
):
    body = {"code": code, "message": message}
    if details:
        body["details"] = details
    return jsonify({"error": body}), status_code


def _flatten_marshmallow_errors(messages, prefix: str = "") -> dict[str, str]:
    flat: dict[str, str] = {}
    if isinstance(messages, dict):
        for key, value in messages.items():
            full_key = f"{prefix}.{key}" if prefix else str(key)
            if isinstance(value, list) and value:
                flat[full_key] = str(value[0])
            elif isinstance(value, dict):
                flat.update(_flatten_marshmallow_errors(value, full_key))
            else:
                flat[full_key] = str(value)
    elif isinstance(messages, list) and messages:
        flat[prefix or "_schema"] = str(messages[0])
    return flat


def register_error_handlers(app) -> None:
    @app.errorhandler(AppError)
    def handle_app_error(err: AppError):
        return error_response(err.code, err.message, err.status_code, err.details)

    @app.errorhandler(ValidationError)
    def handle_validation_error(err: ValidationError):
        details = _flatten_marshmallow_errors(err.messages)
        return error_response(
            "VALIDATION_ERROR",
            "Please fix the highlighted fields",
            422,
            details,
        )

    @app.errorhandler(BadRequest)
    def handle_bad_request(_err):
        return error_response("BAD_REQUEST", "Invalid request body or parameters", 400)

    @app.errorhandler(NotFound)
    def handle_not_found(_err):
        return error_response("NOT_FOUND", "Resource not found", 404)

    @app.errorhandler(MethodNotAllowed)
    def handle_method_not_allowed(_err):
        return error_response("BAD_REQUEST", "Method not allowed", 405)

    @app.errorhandler(Exception)
    def handle_unexpected_error(err: Exception):
        app.logger.exception("Unhandled exception: %s", err)
        return error_response("SERVER_ERROR", "An unexpected error occurred", 500)
