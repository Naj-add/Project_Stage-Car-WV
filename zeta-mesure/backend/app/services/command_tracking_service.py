from app.models.command import Command
from app.models.command_line import CommandLine
from app.models.product import Product
from app.models.operation import Operation
from app.models.vehicle import Vehicle
from app.models.weighing import Weighing
from app.models.section import Section
from app.models.reconciliation import Reconciliation
from app.models.alert import Alert
from app.models.event import Event


def get_command_tracking(command_id):
    # ============================================================
    # 1. COMMAND
    # ============================================================

    command = (
        Command.query
        .filter_by(command_id=command_id)
        .first()
    )

    if command is None:
        return None

    # ============================================================
    # 2. COMMAND PRODUCTS
    # ============================================================

    command_lines = (
        CommandLine.query
        .filter_by(command_id=command_id)
        .order_by(CommandLine.command_line_id)
        .all()
    )

    products = []

    for line in command_lines:

        product = (
            Product.query
            .filter_by(product_id=line.product_id)
            .first()
        )

        products.append({
            "command_line_id": line.command_line_id,
            "product_id": line.product_id,
            "product_code": product.code if product else None,
            "product_name": product.name if product else None,
            "expected_weight": float(line.expected_weight)
        })

    # ============================================================
    # 3. LATEST OPERATION FOR THIS COMMAND
    # ============================================================

    operation = (
        Operation.query
        .filter_by(command_id=command_id)
        .order_by(Operation.operation_id.desc())
        .first()
    )

    # No operation yet: command has only been created.
    if operation is None:
        return {
            "command": {
                "command_id": command.command_id,
                "client_id": command.client_id,
                "operation_type": command.operation_type,
                "status": command.status,
                "created_at": (
                    command.created_at.isoformat()
                    if command.created_at else None
                )
            },
            "products": products,
            "operation": None,
            "weighings": [],
            "reconciliation": None,
            "alert": None,
            "events": []
        }

    # ============================================================
    # 4. VEHICLE
    # ============================================================

    vehicle = (
        Vehicle.query
        .filter_by(vehicle_id=operation.vehicle_id)
        .first()
    )

    vehicle_data = {
        "vehicle_id": vehicle.vehicle_id if vehicle else None,
        "registration_number": (
            vehicle.registration_number
            if vehicle else None
        ),
        "vehicle_type": (
            vehicle.vehicle_type
            if vehicle else None
        ),
        "driver_name": (
            vehicle.driver_name
            if vehicle else None
        )
    }

    # ============================================================
    # 5. WEIGHINGS
    # ============================================================

    weighings = (
        Weighing.query
        .filter_by(operation_id=operation.operation_id)
        .order_by(Weighing.weighed_at)
        .all()
    )

    weighing_data = []

    for weighing in weighings:

        section = (
            Section.query
            .filter_by(section_id=weighing.section_id)
            .first()
        )

        weighing_data.append({
            "weighing_id": weighing.weighing_id,
            "section_id": weighing.section_id,
            "section_code": section.code if section else None,
            "section_name": section.name if section else None,
            "weight": float(weighing.weight),
            "weighed_at": (
                weighing.weighed_at.isoformat()
                if weighing.weighed_at else None
            ),
            "source_s7": weighing.source_s7,
            "is_valid": bool(weighing.is_valid)
        })

    # ============================================================
    # 6. RECONCILIATION
    # ============================================================

    reconciliation = (
        Reconciliation.query
        .filter_by(
            operation_id=operation.operation_id
        )
        .first()
    )

    reconciliation_data = None

    if reconciliation:

        reconciliation_data = {
            "reconciliation_id":
                reconciliation.reconciliation_id,

            "expected_weight":
                float(reconciliation.expected_weight),

            "weighed_weight":
                float(reconciliation.weighed_weight),

            "difference":
                float(reconciliation.difference),

            "applied_threshold":
                float(reconciliation.applied_threshold)
                if reconciliation.applied_threshold is not None
                else None,

            "status":
                reconciliation.status
        }

    # ============================================================
    # 7. ALERT
    # ============================================================

    alert = (
        Alert.query
        .filter_by(
            operation_id=operation.operation_id
        )
        .order_by(Alert.alert_id.desc())
        .first()
    )

    alert_data = None

    if alert:

        alert_data = {
            "alert_id": alert.alert_id,
            "alert_type": alert.alert_type,
            "status": alert.status,
            "created_at": (
                alert.created_at.isoformat()
                if alert.created_at else None
            )
        }

    # ============================================================
    # 8. EVENTS / HISTORY
    # ============================================================

    events = (
        Event.query
        .filter_by(
            operation_id=operation.operation_id
        )
        .order_by(Event.created_at)
        .all()
    )

    event_data = []

    for event in events:

        event_data.append({
            "event_id": event.event_id,
            "event_type": event.event_type,
            "user_id": event.user_id,
            "created_at": (
                event.created_at.isoformat()
                if event.created_at else None
            )
        })

    # ============================================================
    # 9. FINAL RESPONSE
    # ============================================================

    return {
        "command": {
            "command_id": command.command_id,
            "client_id": command.client_id,
            "operation_type": command.operation_type,
            "status": command.status,
            "created_at": (
                command.created_at.isoformat()
                if command.created_at else None
            )
        },

        "products": products,

        "operation": {
            "operation_id": operation.operation_id,
            "status": operation.status,
            "started_at": (
                operation.started_at.isoformat()
                if operation.started_at else None
            ),
            "finished_at": (
                operation.finished_at.isoformat()
                if operation.finished_at else None
            ),
            "vehicle": vehicle_data
        },

        "weighings": weighing_data,

        "reconciliation": reconciliation_data,

        "alert": alert_data,

        "events": event_data
    }