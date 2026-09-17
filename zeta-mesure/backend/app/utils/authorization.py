from functools import wraps

from flask import jsonify
from flask_jwt_extended import (
    verify_jwt_in_request,
    get_jwt
)


def role_required(*allowed_roles):

    def decorator(function):

        @wraps(function)
        def wrapper(*args, **kwargs):

            verify_jwt_in_request()

            claims = get_jwt()

            role_id = claims.get("role_id")

            if role_id not in allowed_roles:
                return jsonify({
                    "message": "Access denied"
                }), 403

            return function(*args, **kwargs)

        return wrapper

    return decorator


def admin_required():
    return role_required(2)


def dispatch_required():
    return role_required(3)


def agent_required():
    return role_required(4)


def client_required():
    return role_required(5)


def back_office_required():
    return role_required(1)