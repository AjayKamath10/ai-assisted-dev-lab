from marshmallow import ValidationError
from flask import jsonify
from werkzeug.exceptions import HTTPException


class AppError(Exception):
    status_code = 500
    code = "SERVER_ERROR"

    def __init__(self, message, details=None):
        super().__init__(message)
        self.message = message
        self.details = details


class BadRequestError(AppError):
    status_code = 400
    code = "BAD_REQUEST"


class UnauthorizedError(AppError):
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


def register_error_handlers(app):
    @app.errorhandler(AppError)
    def handle_app_error(error):
        payload = {
            "error": {
                "code": error.code,
                "message": error.message,
            }
        }
        if error.details is not None:
            payload["error"]["details"] = error.details
        return jsonify(payload), error.status_code

    @app.errorhandler(ValidationError)
    def handle_validation_error(error):
        return jsonify(
            {
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Please fix the highlighted fields",
                    "details": _first_messages(error.messages),
                }
            }
        ), 422

    @app.errorhandler(HTTPException)
    def handle_http_error(error):
        status_code = error.code or 500
        code = "NOT_FOUND" if status_code == 404 else "BAD_REQUEST"
        message = "Resource not found" if status_code == 404 else "Request could not be processed"
        return jsonify({"error": {"code": code, "message": message}}), status_code

    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        app.logger.exception("Unhandled server exception", exc_info=error)
        return jsonify(
            {
                "error": {
                    "code": "SERVER_ERROR",
                    "message": "An unexpected error occurred",
                }
            }
        ), 500


def _first_messages(messages):
    if not isinstance(messages, dict):
        return messages
    result = {}
    for field, value in messages.items():
        if isinstance(value, list) and value:
            result[field] = value[0]
        else:
            result[field] = value
    return result
