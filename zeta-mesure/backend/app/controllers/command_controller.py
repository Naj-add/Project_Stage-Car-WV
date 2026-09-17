from flask import Blueprint, jsonify, request
from flask_jwt_extended import verify_jwt_in_request

from app.services.command_service import (
    get_all_commands,
    get_command,
    get_command_lines,
    create_new_command,
    update_command_status
)
from app.services.command_tracking_service import get_command_tracking


command_bp = Blueprint(
    "commands",
    __name__,
    url_prefix="/api/commands"
)


@command_bp.get("")
def get_commands():

    verify_jwt_in_request()

    commands = get_all_commands()

    result = []

    for command in commands:

        result.append({
            "command_id": command.command_id,
            "client_id": command.client_id,
            "operation_type": command.operation_type,
            "status": command.status,
            "created_at": (
                command.created_at.isoformat()
                if command.created_at
                else None
            )
        })

    return jsonify(result), 200

# ============================================================
# GET COMMAND TRACKING
# ============================================================

@command_bp.get("/<int:command_id>/tracking")
def get_command_tracking_route(command_id):

    verify_jwt_in_request()

    try:

        result = get_command_tracking(command_id)

        if result is None:
            return jsonify({
                "message": "Command not found"
            }), 404

        return jsonify(result), 200

    except Exception as error:

        return jsonify({
            "message": str(error)
        }), 500
@command_bp.get("/<int:command_id>")
def get_one_command(command_id):

    verify_jwt_in_request()

    command = get_command(command_id)

    if command is None:
        return jsonify({
            "message": "Command not found"
        }), 404

    lines = get_command_lines(command_id)

    return jsonify({
        "command_id": command.command_id,
        "client_id": command.client_id,
        "operation_type": command.operation_type,
        "status": command.status,
        "created_at": (
            command.created_at.isoformat()
            if command.created_at
            else None
        ),
        "lines": [
            {
                "command_line_id": line.command_line_id,
                "product_id": line.product_id,
                "expected_weight": float(line.expected_weight)
            }
            for line in lines
        ]
    }), 200


@command_bp.post("")
def create_command():

    verify_jwt_in_request()

    data = request.get_json()

    if not data:
        return jsonify({
            "message": "Request body is required"
        }), 400

    required = [
        "client_id",
        "operation_type",
        "lines"
    ]

    for field in required:

        if data.get(field) is None:

            return jsonify({
                "message": f"{field} is required"
            }), 400

    if not isinstance(data["lines"], list) or len(data["lines"]) == 0:

        return jsonify({
            "message": "At least one command line is required"
        }), 400

    for line in data["lines"]:

        if line.get("product_id") is None:
            return jsonify({
                "message": "product_id is required"
            }), 400

        if line.get("expected_weight") is None:
            return jsonify({
                "message": "expected_weight is required"
            }), 400

    try:

        command = create_new_command(
            client_id=int(data["client_id"]),
            operation_type=data["operation_type"],
            lines=data["lines"]
        )

        return jsonify({
            "message": "Command created successfully",
            "command_id": command.command_id
        }), 201

    except Exception as error:

        return jsonify({
            "message": str(error)
        }), 400


@command_bp.put("/<int:command_id>/status")
def update_status(command_id):

    verify_jwt_in_request()

    data = request.get_json()

    if not data or not data.get("status"):

        return jsonify({
            "message": "status is required"
        }), 400

    command = update_command_status(
        command_id,
        data["status"]
    )

    if command is None:

        return jsonify({
            "message": "Command not found"
        }), 404

    return jsonify({
        "message": "Command status updated",
        "command_id": command.command_id,
        "status": command.status
    }), 200