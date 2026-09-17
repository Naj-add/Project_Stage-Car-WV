from datetime import datetime

from flask import Blueprint, jsonify, request

from flask_jwt_extended import (
    verify_jwt_in_request,
    get_jwt_identity
)
from app.models.operation import Operation
from app.models.dispatch import Dispatch
from app.models.command import Command
from app.models.command_line import CommandLine
from app.models.product import Product
from app.models.section import Section
from app.models.section_product import SectionProduct
from app.models.vehicle import Vehicle
from app.models.client import Client

from app.db.database import db



from app.services.operation_service import (
    get_all_operations,
    get_operation,
    create_new_operation,
    start_operation,
    finish_operation,
    prepare_operation_from_command,
    get_operation_sections
)

from app.services.acquisition_client import (
    configure_operation as configure_acquisition,
    validate_weighing,
    start_weighing,
    get_weighing_status,
    cancel_weighing
)

from app.services.weighing_service import (
    save_validated_weighing,
    get_operation_weighings
)

from app.services.event_service import (
    record_event,
    get_operation_events
)

from app.services.reconciliation_service import (
    reconcile_operation
)

from app.services.alert_service import (
    create_weight_discrepancy_alert
)
from app.services.operation_service import _sync_command_status

operation_bp = Blueprint(
    "operations",
    __name__,
    url_prefix="/api/operations"
)


# ============================================================
# GET ALL OPERATIONS
# ============================================================

@operation_bp.get("")
def get_operations():

    verify_jwt_in_request()

    operations = get_all_operations()

    result = []

    for operation in operations:

        result.append({
            "operation_id": operation.operation_id,
            "command_id": operation.command_id,
            "vehicle_id": operation.vehicle_id,
            "beneficiary_client_id":
                operation.beneficiary_client_id,
            "operation_type":
                operation.operation_type,
            "status":
                operation.status,
            "started_at":
                operation.started_at.isoformat()
                if operation.started_at else None,
            "finished_at":
                operation.finished_at.isoformat()
                if operation.finished_at else None
        })

    return jsonify(result), 200


# ============================================================
# CREATE OPERATION FROM COMMAND
# ============================================================

@operation_bp.post("/from-command")
def create_operation_from_command():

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

    if data.get("vehicle_id") is None:
        return jsonify({
            "message": "vehicle_id is required"
        }), 400

    try:

        result, error = prepare_operation_from_command(
            command_id=int(data["command_id"]),
            vehicle_id=int(data["vehicle_id"]),
            beneficiary_client_id=(
                int(data["beneficiary_client_id"])
                if data.get("beneficiary_client_id") is not None
                else None
            )
        )

        if error:
            return jsonify({
                "message": error
            }), 400

        operation = result["operation"]

        acquisition_sections = [
            {
                "section_id": section["section_id"],
                "code": section["code"],
                "expected_weight": section["expected_weight"]
            }
            for section in result["sections"]
        ]

        acquisition_result = configure_acquisition(
            operation_id=operation.operation_id,
            sections=acquisition_sections
        )

        return jsonify({
            "message": "Operation prepared successfully",
            "operation_id": operation.operation_id,
            "command_id": operation.command_id,
            "vehicle_id": operation.vehicle_id,
            "operation_type": operation.operation_type,
            "status": operation.status,
            "sections": result["sections"],
            "acquisition": acquisition_result
        }), 201

    except Exception as error:

        return jsonify({
            "message": str(error)
        }), 400


# ============================================================
# GET WEIGHING STATUS
# ============================================================

@operation_bp.get("/<int:operation_id>/weighing-status")
def get_weighing_status_route(operation_id):
    verify_jwt_in_request()

    section_code = request.args.get("section_code")

    try:
        # 1. Get operation from Oracle
        operation = get_operation(operation_id)

        if operation is None:
            return jsonify({
                "message": "Operation not found"
            }), 404

        # 2. Resolve sections belonging to this operation
        sections, sections_error = get_operation_sections(operation_id)

        if sections_error:
            return jsonify({
                "message": sections_error
            }), 400

        if not sections:
            return jsonify({
                "message": "No sections found for this operation."
            }), 400

        # 3. Validate requested section
        if section_code:
            valid_section_codes = {
                section["code"]
                for section in sections
            }

            if section_code not in valid_section_codes:
                return jsonify({
                    "message": (
                        f"Section {section_code} "
                        f"is not assigned to operation {operation_id}."
                    )
                }), 404

        # 4. Make sure Acquisition knows this operation.
        #
        # Acquisition keeps operations in memory.
        # If it was restarted, the operation may have disappeared.
        acquisition_sections = [
            {
                "section_id": section["section_id"],
                "code": section["code"],
                "expected_weight": section["expected_weight"]
            }
            for section in sections
        ]

        configure_acquisition(
            operation_id=operation_id,
            sections=acquisition_sections
        )

        # 5. Ask Acquisition for the current weighing status
        result = get_weighing_status(
            operation_id=operation_id,
            section_code=section_code
        )

        return jsonify(result), 200

    except Exception as error:
        print(
            f"[WEIGHING STATUS] ERROR "
            f"operation={operation_id}, "
            f"section={section_code}: {error}"
        )

        db.session.rollback()

        return jsonify({
            "message": str(error)
        }), 502

@operation_bp.get("/assigned")
def get_assigned_operations():

    verify_jwt_in_request()

    try:

        # ==================================================
        # 1. Current logged-in agent
        # ==================================================

        agent_id = int(get_jwt_identity())

        print(
            f"[ASSIGNED] Logged-in agent ID: {agent_id}"
        )


        # ==================================================
        # 2. Find dispatches assigned to this agent
        # ==================================================

        dispatches = (
            Dispatch.query
            .filter_by(user_id=agent_id)
            .order_by(
                Dispatch.dispatch_id.desc()
            )
            .all()
        )

        print(
            f"[ASSIGNED] Dispatches found: "
            f"{len(dispatches)}"
        )


        if not dispatches:

            print(
                "[ASSIGNED] No dispatch found "
                f"for agent {agent_id}"
            )

            return jsonify([]), 200


        command_ids = [
            dispatch.command_id
            for dispatch in dispatches
        ]

        print(
            f"[ASSIGNED] Command IDs: "
            f"{command_ids}"
        )


        # ==================================================
        # 3. Find operations belonging to those commands
        # ==================================================

        operations = (
            Operation.query
            .filter(
                Operation.command_id.in_(command_ids)
            )
            .order_by(
                Operation.operation_id.desc()
            )
            .all()
        )

        print(
            f"[ASSIGNED] Operations found: "
            f"{len(operations)}"
        )

        print(
            "[ASSIGNED] Operation IDs: "
            f"{[op.operation_id for op in operations]}"
        )


        result = []


        # ==================================================
        # 4. Build response
        # ==================================================

        for operation in operations:

            # ------------------------------------------
            # Command
            # ------------------------------------------

            command = (
                Command.query
                .filter_by(
                    command_id=operation.command_id
                )
                .first()
            )

            if command is None:

                print(
                    f"[ASSIGNED] Operation "
                    f"{operation.operation_id}: "
                    f"command not found"
                )

                continue


            # ------------------------------------------
            # Client
            # ------------------------------------------

            client = (
                Client.query
                .filter_by(
                    client_id=command.client_id
                )
                .first()
            )


            # ------------------------------------------
            # Vehicle
            # ------------------------------------------

            vehicle = (
                Vehicle.query
                .filter_by(
                    vehicle_id=operation.vehicle_id
                )
                .first()
            )


            # ------------------------------------------
            # Command lines
            # ------------------------------------------

            command_lines = (
                CommandLine.query
                .filter_by(
                    command_id=command.command_id
                )
                .order_by(
                    CommandLine.command_line_id
                )
                .all()
            )

            print(
                f"[ASSIGNED] Operation "
                f"{operation.operation_id}: "
                f"{len(command_lines)} command lines"
            )


            sections = []


            # ==================================================
            # 5. Build sections
            # ==================================================

            for line in command_lines:

                product = (
                    Product.query
                    .filter_by(
                        product_id=line.product_id
                    )
                    .first()
                )

                if product is None:

                    print(
                        f"[ASSIGNED] Product "
                        f"{line.product_id} "
                        f"not found"
                    )

                    continue


                section_product = (
                    SectionProduct.query
                    .filter_by(
                        product_id=product.product_id
                    )
                    .first()
                )

                if section_product is None:

                    print(
                        f"[ASSIGNED] No section "
                        f"for product "
                        f"{product.product_id}"
                    )

                    continue


                section = (
                    Section.query
                    .filter_by(
                        section_id=
                        section_product.section_id
                    )
                    .first()
                )

                if section is None:

                    print(
                        f"[ASSIGNED] Section "
                        f"{section_product.section_id} "
                        f"not found"
                    )

                    continue


                sections.append({

                    "section_id":
                        section.section_id,

                    "section_code":
                        section.code,

                    "section_name":
                        section.name,

                    "product_id":
                        product.product_id,

                    "product_code":
                        product.code,

                    "product_name":
                        product.name,

                    "expected_weight":
                        float(line.expected_weight)

                })


            # ==================================================
            # 6. Add operation
            # ==================================================

            result.append({

                "operation_id":
                    operation.operation_id,

                "command_id":
                    operation.command_id,

                "operation_type":
                    operation.operation_type,

                "status":
                    operation.status,

                "vehicle": {

                    "vehicle_id":
                        vehicle.vehicle_id
                        if vehicle else None,

                    "registration_number":
                        vehicle.registration_number
                        if vehicle else None,

                    "vehicle_type":
                        vehicle.vehicle_type
                        if vehicle else None,

                    "driver_name":
                        vehicle.driver_name
                        if vehicle else None

                },

                "client": {

                    "client_id":
                        client.client_id
                        if client else None,

                    "name":
                        client.name
                        if client else None

                },

                "sections":
                    sections

            })


        # ==================================================
        # 7. Final response
        # ==================================================

        print(
            f"[ASSIGNED] Returning "
            f"{len(result)} operations"
        )

        print(
            "[ASSIGNED] IDs returned: "
            f"{[item['operation_id'] for item in result]}"
        )


        return jsonify(result), 200


    except Exception as error:

        print(
            "[ASSIGNED] ERROR:",
            str(error)
        )

        return jsonify({

            "message":
                str(error)

        }), 500
# ============================================================
# GET ONE OPERATION
# ============================================================

@operation_bp.get("/<int:operation_id>")
def get_one_operation(operation_id):

    verify_jwt_in_request()

    operation = get_operation(operation_id)

    if operation is None:
        return jsonify({
            "message": "Operation not found"
        }), 404

    return jsonify({
        "operation_id": operation.operation_id,
        "command_id": operation.command_id,
        "vehicle_id": operation.vehicle_id,
        "beneficiary_client_id":
            operation.beneficiary_client_id,
        "operation_type":
            operation.operation_type,
        "status":
            operation.status,
        "started_at":
            operation.started_at.isoformat()
            if operation.started_at else None,
        "finished_at":
            operation.finished_at.isoformat()
            if operation.finished_at else None
    }), 200


# ============================================================
# CREATE OPERATION
# ============================================================

@operation_bp.post("")
def create_operation():

    verify_jwt_in_request()

    data = request.get_json()

    if not data:
        return jsonify({
            "message": "Request body is required"
        }), 400

    required = [
        "command_id",
        "vehicle_id",
        "beneficiary_client_id",
        "operation_type"
    ]

    for field in required:

        if data.get(field) is None:
            return jsonify({
                "message": f"{field} is required"
            }), 400

    try:

        operation = create_new_operation(
            command_id=int(data["command_id"]),
            vehicle_id=int(data["vehicle_id"]),
            beneficiary_client_id=int(
                data["beneficiary_client_id"]
            ),
            operation_type=data["operation_type"]
        )

        return jsonify({
            "message": "Operation created successfully",
            "operation_id": operation.operation_id
        }), 201

    except Exception as error:

        return jsonify({
            "message": str(error)
        }), 400


# ============================================================
# START OPERATION / WEIGHING
# ============================================================

@operation_bp.put("/<int:operation_id>/start")
def start_operation_route(operation_id):

    verify_jwt_in_request()

    try:

        # ==================================================
        # 1. Find existing operation
        # ==================================================

        operation = get_operation(operation_id)

        if operation is None:
            return jsonify({
                "message": "Operation not found"
            }), 404

        # ==================================================
        # 2. Do not restart completed/cancelled operation
        # ==================================================

        if operation.status == "COMPLETED":
            return jsonify({
                "message": "Operation is already completed."
            }), 400

        if operation.status == "CANCELLED":
            return jsonify({
                "message": "Operation is cancelled."
            }), 400

        # ==================================================
        # 3. Resolve sections WITHOUT creating operation
        # ==================================================

        sections, sections_error = get_operation_sections(
            operation_id
        )

        if sections_error:
            return jsonify({
                "message": sections_error
            }), 400

        if not sections:
            return jsonify({
                "message": "No sections found for this operation."
            }), 400

        # ==================================================
        # 4. Configure acquisition
        #
        # Safe after acquisition restart.
        # ==================================================

        acquisition_sections = [
            {
                "section_id": section["section_id"],
                "code": section["code"],
                "expected_weight": section["expected_weight"]
            }
            for section in sections
        ]

        configure_acquisition(
            operation_id=operation_id,
            sections=acquisition_sections
        )

        # ==================================================
        # 5. Start acquisition
        # ==================================================

        first_section = sections[0]

        section_code = first_section["code"]

        acquisition_result = start_weighing(
            operation_id=operation_id,
            section_code=section_code
        )

        # ==================================================
        # 6. Mark Oracle operation IN_PROGRESS
        # ==================================================
        
        operation, error = start_operation(operation_id)

        if error:
            return jsonify({
                "message": error
            }), 400

        # ==================================================
        # 7. Record event
        # ==================================================

        user_id = int(get_jwt_identity())

        record_event(
            operation_id=operation_id,
            event_type="WEIGHING_STARTED",
            user_id=user_id
        )

        # ==================================================
        # 8. Return response
        # ==================================================

        return jsonify({
            "message": "Operation started",
            "operation_id": operation.operation_id,
            "status": operation.status,
            "section_code": section_code,
            "acquisition": acquisition_result
        }), 200

    except Exception as error:

        db.session.rollback()

        return jsonify({
            "message": str(error)
        }), 502

# ============================================================
# VALIDATE WEIGHING
# ============================================================

@operation_bp.post(
    "/<int:operation_id>/weighing/validate"
)
def validate_weighing_route(operation_id):

    verify_jwt_in_request()

    user_id = int(get_jwt_identity())

    data = request.get_json(silent=True) or {}

    section_code = data.get("section_code")

    if not section_code:

        return jsonify({
            "message": "section_code is required"
        }), 400

    try:

        # ==================================================
        # 1. Find operation
        # ==================================================

        operation = get_operation(operation_id)

        if operation is None:

            return jsonify({
                "message": "Operation not found"
            }), 404

        if operation.status == "COMPLETED":
            return jsonify({
                "message": "Operation is already completed."
            }), 400
        # ==================================================
        # 2. Validate weighing in acquisition
        # ==================================================

        acquisition_result = validate_weighing(
            operation_id=operation_id,
            section_code=section_code,
            user_id=user_id
        )


        # ==================================================
        # 3. Save final weighing in Oracle
        # ==================================================

        saved_weighing = save_validated_weighing(

            operation_id=operation_id,

            section_id=int(
                acquisition_result["section_id"]
            ),

            weight=float(
                acquisition_result["current_weight"]
            ),

            source_s7=
                acquisition_result["source_s7"]
        )


        # ==================================================
        # 4. Save WEIGHT_STABLE event
        # ==================================================

        record_event(
            operation_id=operation_id,
            event_type="WEIGHT_STABLE",
            user_id=user_id
        )


        # ==================================================
        # 5. Save WEIGHING_VALIDATED event
        # ==================================================

        record_event(
            operation_id=operation_id,
            event_type="WEIGHING_VALIDATED",
            user_id=user_id
        )


        # ==================================================
        # 6. Reconciliation
        # ==================================================

        reconciliation = reconcile_operation(
            operation_id
        )


        # ==================================================
        # 7. Alert if discrepancy
        # ==================================================

        alert = None

        if reconciliation.status == "DISCREPANCY":

            alert = create_weight_discrepancy_alert(
                operation_id
            )


        # ==================================================
        # 8. Complete operation
        # ==================================================

        operation.status = "COMPLETED"

        operation.finished_at = datetime.now()

        db.session.commit()
        _sync_command_status(operation) 

        # ==================================================
        # 9. Response
        # ==================================================

        return jsonify({

            "message":
                "Operation completed successfully",

            "operation": {

                "operation_id":
                    operation.operation_id,

                "status":
                    operation.status,

                "finished_at":
                    operation.finished_at.isoformat()
            },

            "weighing": {

                "weighing_id":
                    saved_weighing.weighing_id,

                "section_code":
                    section_code,

                "weight":
                    float(saved_weighing.weight),

                "source_s7":
                    saved_weighing.source_s7,

                "is_valid":
                    saved_weighing.is_valid
            },

            "reconciliation": {

                "reconciliation_id":
                    reconciliation.reconciliation_id,

                "expected_weight":
                    float(
                        reconciliation.expected_weight
                    ),

                "weighed_weight":
                    float(
                        reconciliation.weighed_weight
                    ),

                "difference":
                    float(
                        reconciliation.difference
                    ),

                "applied_threshold":
                    float(
                        reconciliation.applied_threshold
                    ),

                "status":
                    reconciliation.status
            },

            "alert": (

                {

                    "alert_id":
                        alert.alert_id,

                    "alert_type":
                        alert.alert_type,

                    "status":
                        alert.status

                }

                if alert else None
            )

        }), 200


    except Exception as error:

        db.session.rollback()

        return jsonify({
            "message": str(error)
        }), 400

# ============================================================
# CANCEL WEIGHING
# ============================================================

@operation_bp.post(
    "/<int:operation_id>/weighing/cancel"
)
def cancel_weighing_route(operation_id):

    verify_jwt_in_request()

    data = request.get_json(silent=True) or {}

    section_code = data.get("section_code")

    if not section_code:
        return jsonify({
            "message": "section_code is required"
        }), 400

    try:

        operation = get_operation(operation_id)

        if operation is None:
            return jsonify({
                "message": "Operation not found"
            }), 404

        user_id = get_jwt_identity()

        result = cancel_weighing(
            operation_id=operation_id,
            section_code=section_code
        )

        record_event(
            operation_id=operation_id,
            event_type="WEIGHING_CANCELLED",
            user_id=int(user_id)
        )

        return jsonify({
            "message": "Weighing cancelled",
            "operation_id": operation_id,
            "section_code": section_code,
            "acquisition": result
        }), 200

    except Exception as error:

        return jsonify({
            "message": str(error)
        }), 502


# ============================================================
# GET OPERATION WEIGHINGS
# ============================================================

@operation_bp.get(
    "/<int:operation_id>/weighings"
)
def get_operation_weighings_route(operation_id):

    verify_jwt_in_request()

    weighings = get_operation_weighings(
        operation_id
    )

    return jsonify([
        {
            "weighing_id":
                w.weighing_id,

            "operation_id":
                w.operation_id,

            "section_id":
                w.section_id,

            "weight":
                float(w.weight),

            "weighed_at":
                w.weighed_at.isoformat()
                if w.weighed_at else None,

            "source_s7":
                w.source_s7,

            "is_valid":
                w.is_valid
        }

        for w in weighings
    ]), 200


# ============================================================
# GET OPERATION EVENTS
# ============================================================

@operation_bp.get(
    "/<int:operation_id>/events"
)
def get_operation_events_route(
    operation_id
):

    verify_jwt_in_request()

    events = get_operation_events(
        operation_id
    )

    return jsonify([

        {
            "event_id":
                event.event_id,

            "operation_id":
                event.operation_id,

            "event_type":
                event.event_type,

            "user_id":
                event.user_id,

            "created_at":
                event.created_at.isoformat()
                if event.created_at
                else None
        }

        for event in events

    ]), 200

# ============================================================
# FINISH OPERATION
# ============================================================

@operation_bp.put(
    "/<int:operation_id>/finish"
)
def finish_operation_route(operation_id):

    verify_jwt_in_request()

    operation, error = finish_operation(
        operation_id
    )

    if error:
        return jsonify({
            "message": error
        }), 404

    return jsonify({
        "message": "Operation completed",
        "operation_id": operation.operation_id,
        "status": operation.status
    }), 200