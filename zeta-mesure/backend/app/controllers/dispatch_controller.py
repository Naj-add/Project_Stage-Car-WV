from flask import Blueprint, jsonify, request

from flask_jwt_extended import (
    verify_jwt_in_request
)

from app.services.dispatch_service import (
    get_all_dispatches,
    get_dispatch,
    create_new_dispatch
)


dispatch_bp = Blueprint(
    "dispatches",
    __name__,
    url_prefix="/api/dispatches"
)


@dispatch_bp.get("")
def get_dispatches():

    verify_jwt_in_request()

    dispatches = get_all_dispatches()

    result = []

    for dispatch in dispatches:

        result.append({

            "dispatch_id":
                dispatch.dispatch_id,

            "command_id":
                dispatch.command_id,

            "user_id":
                dispatch.user_id,

            "assigned_at":
                (
                    dispatch.assigned_at.isoformat()
                    if dispatch.assigned_at
                    else None
                )

        })

    return jsonify(result), 200


@dispatch_bp.get("/<int:dispatch_id>")
def get_one_dispatch(dispatch_id):

    verify_jwt_in_request()

    dispatch = get_dispatch(
        dispatch_id
    )

    if dispatch is None:

        return jsonify({
            "message": "Dispatch not found"
        }), 404

    return jsonify({

        "dispatch_id":
            dispatch.dispatch_id,

        "command_id":
            dispatch.command_id,

        "user_id":
            dispatch.user_id,

        "assigned_at":
            (
                dispatch.assigned_at.isoformat()
                if dispatch.assigned_at
                else None
            )

    }), 200


@dispatch_bp.post("")
def create_dispatch():

    verify_jwt_in_request()

    data = request.get_json()

    if not data:
        return jsonify({
            "message": "Request body is required"
        }), 400

    if data.get("command_id") is None:
        return jsonify({
            "message": "command_id is required"
        }), 400

    if data.get("user_id") is None:
        return jsonify({
            "message": "user_id is required"
        }), 400

    if data.get("vehicle_id") is None:
        return jsonify({
            "message": "vehicle_id is required"
        }), 400

    try:

        command_id = int(data["command_id"])
        user_id = int(data["user_id"])
        vehicle_id = int(data["vehicle_id"])

        # ==================================================
        # 1. Prevent duplicate assignment
        # ==================================================

        from app.models.dispatch import Dispatch

        existing_dispatch = Dispatch.query.filter_by(
            command_id=command_id,
            user_id=user_id
        ).first()

        if existing_dispatch:

            return jsonify({
                "message":
                    "This command is already assigned to this agent.",
                "dispatch_id":
                    existing_dispatch.dispatch_id
            }), 409

        # ==================================================
        # 2. Create dispatch
        # ==================================================

        dispatch = create_new_dispatch(
            command_id=command_id,
            user_id=user_id
        )

        # ==================================================
        # 3. Automatically prepare ONE operation
        # ==================================================

        from app.models.command import Command
        from app.services.operation_service import (
            prepare_operation_from_command
        )

        command = Command.query.filter_by(
            command_id=command_id
        ).first()

        if command is None:

            return jsonify({
                "message": "Command not found"
            }), 404

        result, operation_error = (
            prepare_operation_from_command(
                command_id=command_id,
                vehicle_id=vehicle_id,
                beneficiary_client_id=command.client_id
            )
        )

        if operation_error:

            return jsonify({
                "message": operation_error
            }), 400

        operation = result["operation"]
        sections = result["sections"]

        # ==================================================
        # 4. Configure acquisition
        # ==================================================

        from app.services.acquisition_client import (
            configure_operation
        )

        acquisition_sections = [

            {
                "section_id":
                    section["section_id"],

                "code":
                    section["code"],

                "expected_weight":
                    section["expected_weight"]
            }

            for section in sections
        ]

        acquisition_result = configure_operation(
            operation_id=operation.operation_id,
            sections=acquisition_sections
        )

        # ==================================================
        # 5. Return everything
        # ==================================================

        return jsonify({

            "message":
                "Command assigned and operation prepared successfully",

            "dispatch": {

                "dispatch_id":
                    dispatch.dispatch_id,

                "command_id":
                    dispatch.command_id,

                "user_id":
                    dispatch.user_id,

                "assigned_at":
                    (
                        dispatch.assigned_at.isoformat()
                        if dispatch.assigned_at
                        else None
                    )
            },

            "operation": {

                "operation_id":
                    operation.operation_id,

                "status":
                    operation.status,

                "command_id":
                    operation.command_id,

                "vehicle_id":
                    operation.vehicle_id,

                "operation_type":
                    operation.operation_type,

                "sections":
                    sections
            },

            "acquisition":
                acquisition_result

        }), 201

    except Exception as error:

        from app.db.database import db

        db.session.rollback()

        return jsonify({
            "message": str(error)
        }), 400