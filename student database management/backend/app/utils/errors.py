from flask import jsonify
from marshmallow import ValidationError
from werkzeug.exceptions import BadRequest, UnsupportedMediaType

from app.utils.responses import error_response


def _validation_details(messages):
    details = {}
    for field, errors in messages.items():
        details[field] = "; ".join(errors) if isinstance(errors, list) else str(errors)
    return details


def register_error_handlers(app):
    @app.errorhandler(ValidationError)
    def handle_validation_error(error):
        return (
            jsonify(
                error_response(
                    "VALIDATION_ERROR",
                    "Please fix the highlighted fields",
                    _validation_details(error.messages),
                )
            ),
            422,
        )

    @app.errorhandler(BadRequest)
    def handle_bad_request(error):
        return jsonify(error_response("BAD_REQUEST", "Malformed JSON request")), 400

    @app.errorhandler(UnsupportedMediaType)
    def handle_unsupported_media_type(error):
        return (
            jsonify(
                error_response(
                    "BAD_REQUEST",
                    "Content-Type must be application/json",
                )
            ),
            400,
        )
