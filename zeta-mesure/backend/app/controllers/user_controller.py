from flask import Blueprint, jsonify, request

from app.services.user_service import (get_all_users , create_new_user , get_user, update_existing_user)
from app.utils.authorization import admin_required


user_bp = Blueprint(
    "users",
    __name__,
    url_prefix="/api/users"
)


@user_bp.get("")
@admin_required()
def get_users():

    users = get_all_users()

    result = []

    for user in users:

        result.append({
            "user_id": user.user_id,
            "username": user.username,
            "full_name": user.full_name,
            "email": user.email,
            "is_active": user.is_active,
            "role_id": user.role_id
        })

    return jsonify(result), 200
@user_bp.post("")
@admin_required()
def create_user():

    data = request.get_json()

    if not data:
        return jsonify({
            "message": "Request body is required"
        }), 400

    username = data.get("username")
    password = data.get("password")
    full_name = data.get("full_name")
    email = data.get("email")
    role_id = data.get("role_id")

    if not username or not password or not role_id:
        return jsonify({
            "message": "Username, password and role_id are required"
        }), 400

    try:
        role_id = int(role_id)
    except (ValueError, TypeError):
        return jsonify({
            "message": "role_id must be an integer"
        }), 400

    user, error = create_new_user(
        username=username,
        password=password,
        full_name=full_name,
        email=email,
        role_id=role_id
    )

    if error:
        return jsonify({
            "message": error
        }), 400

    return jsonify({
        "message": "User created successfully",
        "user": {
            "user_id": user.user_id,
            "username": user.username,
            "full_name": user.full_name,
            "email": user.email,
            "is_active": user.is_active,
            "role_id": user.role_id
        }
    }), 201
# =========================
# GET ONE USER
# =========================

@user_bp.get("/<int:user_id>")
@admin_required()
def get_one_user(user_id):

    user = get_user(user_id)

    if user is None:
        return jsonify({
            "message": "User not found"
        }), 404

    return jsonify({
        "user_id": user.user_id,
        "username": user.username,
        "full_name": user.full_name,
        "email": user.email,
        "is_active": user.is_active,
        "role_id": user.role_id
    }), 200
# =========================
# UPDATE USER
# =========================

@user_bp.put("/<int:user_id>")
@admin_required()
def update_user(user_id):

    data = request.get_json()

    if not data:
        return jsonify({
            "message": "Request body is required"
        }), 400

    full_name = data.get("full_name")
    email = data.get("email")
    role_id = data.get("role_id")
    is_active = data.get("is_active")

    # Convert role_id if provided
    if role_id is not None:

        try:
            role_id = int(role_id)

        except (ValueError, TypeError):

            return jsonify({
                "message": "role_id must be an integer"
            }), 400

    # Convert is_active if provided
    if is_active is not None:

        try:
            is_active = int(is_active)

        except (ValueError, TypeError):

            return jsonify({
                "message": "is_active must be an integer"
            }), 400

        if is_active not in [0, 1]:

            return jsonify({
                "message": "is_active must be 0 or 1"
            }), 400

    user, error = update_existing_user(
        user_id=user_id,
        full_name=full_name,
        email=email,
        role_id=role_id,
        is_active=is_active
    )

    if error:

        return jsonify({
            "message": error
        }), 400

    return jsonify({
        "message": "User updated successfully",
        "user": {
            "user_id": user.user_id,
            "username": user.username,
            "full_name": user.full_name,
            "email": user.email,
            "is_active": user.is_active,
            "role_id": user.role_id
        }
    }), 200
# =========================
# DELETE / DEACTIVATE USER
# =========================

@user_bp.delete("/<int:user_id>")
@admin_required()
def delete_user(user_id):

    user = get_user(user_id)

    if user is None:
        return jsonify({
            "message": "User not found"
        }), 404

    # Don't physically delete the database record.
    # Deactivate the user instead.
    user, error = update_existing_user(
        user_id=user_id,
        is_active=0
    )

    if error:
        return jsonify({
            "message": error
        }), 400

    return jsonify({
        "message": "User deactivated successfully",
        "user": {
            "user_id": user.user_id,
            "username": user.username,
            "full_name": user.full_name,
            "email": user.email,
            "is_active": user.is_active,
            "role_id": user.role_id
        }
    }), 200