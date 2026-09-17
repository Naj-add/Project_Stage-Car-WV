from flask import Blueprint, jsonify, request

from flask_jwt_extended import (
    jwt_required,
    get_jwt,
    get_jwt_identity
)

from app.services.auth_service import authenticate


auth_bp = Blueprint(
    "auth",
    __name__,
    url_prefix="/api/auth"
)


@auth_bp.post("/login")
def login():

    data = request.get_json()

    if not data:

        return jsonify({
            "message": "Request body is required"
        }), 400

    username = data.get("username")
    password = data.get("password")

    if not username or not password:

        return jsonify({
            "message": "Username and password are required"
        }), 400

    result = authenticate(
        username,
        password
    )

    if result is None:

        return jsonify({
            "message": "Invalid username or password"
        }), 401

    return jsonify({

        "message": "Login successful",

        **result

    }), 200


@auth_bp.get("/me")
@jwt_required()
def me():

    claims = get_jwt()

    return jsonify({

        "user_id": get_jwt_identity(),

        "username": claims["username"],

        "role_id": claims["role_id"]

    }), 200


@auth_bp.post("/logout")
@jwt_required()
def logout():

    return jsonify({

        "message": "Logout successful"

    }), 200