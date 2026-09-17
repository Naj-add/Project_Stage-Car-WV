from datetime import datetime

from app.models.operation import Operation
from app.models.command import Command
from app.models.command_line import CommandLine
from app.models.section_product import SectionProduct
from app.models.section import Section
from app.models.product import Product

from app.repositories.operation_repository import (
    find_all_operations,
    find_operation_by_id,
    create_operation,
    update_operation
)
from app.db.database import db

def get_all_operations():
    return find_all_operations()


def get_operation(operation_id):
    return find_operation_by_id(operation_id)


def create_new_operation(
    command_id,
    vehicle_id,
    beneficiary_client_id,
    operation_type
):
    """
    Low-level operation creation.

    Normally the application should use
    prepare_operation_from_command() instead.
    """

    operation = Operation(
        command_id=command_id,
        vehicle_id=vehicle_id,
        beneficiary_client_id=beneficiary_client_id,
        operation_type=operation_type,
        status="PENDING"
    )

    create_operation(operation)

    return operation


def start_operation(operation_id):

    operation = find_operation_by_id(operation_id)

    if operation is None:
        return None, "Operation not found"

    if operation.status == "COMPLETED":
        return None, "Operation is already completed"

    if operation.status == "CANCELLED":
        return None, "Operation is cancelled"

    # Idempotent:
    # clicking Start again does not create/change another operation.
    if operation.status == "IN_PROGRESS":
        return operation, None

    operation.status = "IN_PROGRESS"
    operation.started_at = datetime.now()

    update_operation(operation)

    return operation, None


def finish_operation(operation_id):

    operation = find_operation_by_id(operation_id)

    if operation is None:
        return None, "Operation not found"

    operation.status = "COMPLETED"
    operation.finished_at = datetime.now()

    update_operation(operation)

    return operation, None


def _resolve_command_sections(command_id):

    """
    Resolve command lines into warehouse sections.

    IMPORTANT:
    This function NEVER creates an Operation.
    """

    command = Command.query.filter_by(
        command_id=command_id
    ).first()

    if command is None:
        return None, "Command not found"

    command_lines = (
        CommandLine.query
        .filter_by(command_id=command_id)
        .order_by(CommandLine.command_line_id)
        .all()
    )

    if not command_lines:
        return None, "Command has no products"

    sections = []

    for line in command_lines:

        section_product = (
            SectionProduct.query
            .filter_by(product_id=line.product_id)
            .first()
        )

        if section_product is None:
            return None, (
                f"No section assigned to product "
                f"{line.product_id}"
            )

        section = Section.query.filter_by(
            section_id=section_product.section_id
        ).first()

        if section is None:
            return None, "Section not found"

        product = Product.query.filter_by(
            product_id=line.product_id
        ).first()

        if product is None:
            return None, "Product not found"

        sections.append({
            "section_id": section.section_id,
            "code": section.code,
            "name": section.name,
            "product_id": product.product_id,
            "product_code": product.code,
            "product_name": product.name,
            "expected_weight": float(line.expected_weight)
        })

    return sections, None


def get_operation_sections(operation_id):

    """
    Resolve sections for an existing operation.

    NEVER creates an operation.
    """

    operation = find_operation_by_id(operation_id)

    if operation is None:
        return None, "Operation not found"

    return _resolve_command_sections(operation.command_id)


def prepare_operation_from_command(
    command_id,
    vehicle_id,
    beneficiary_client_id=None
):
    """
    Create ONE active operation for a command + vehicle.

    If one already exists and is not completed/cancelled,
    reuse it.

    This makes the endpoint idempotent.
    """

    sections, error = _resolve_command_sections(command_id)

    if error:
        return None, error

    existing_operation = (
        Operation.query
        .filter_by(
            command_id=command_id,
            vehicle_id=vehicle_id
        )
        .filter(
            Operation.status.notin_(
                ["COMPLETED", "CANCELLED"]
            )
        )
        .order_by(
            Operation.operation_id.desc()
        )
        .first()
    )

    if existing_operation is not None:

        return {
            "operation": existing_operation,
            "sections": sections,
            "created": False
        }, None

    command = Command.query.filter_by(
        command_id=command_id
    ).first()

    operation = Operation(
        command_id=command_id,
        vehicle_id=vehicle_id,
        beneficiary_client_id=beneficiary_client_id,
        operation_type=command.operation_type,
        status="PENDING"
    )

    create_operation(operation)

    return {
        "operation": operation,
        "sections": sections,
        "created": True
    }, None

# ============================================================
# COMMAND STATUS SYNC HELPER  (NEW)
# ============================================================

def _sync_command_status(operation):

    if operation is None:
        return

    command = Command.query.filter_by(
        command_id=operation.command_id
    ).first()

    if command is None:
        return

    operations = (
        Operation.query
        .filter_by(command_id=operation.command_id)
        .all()
    )

    if not operations:
        return

    statuses = [
        (op.status or "").upper()
        for op in operations
    ]

    if "IN_PROGRESS" in statuses:
        new_status = "IN_PROGRESS"

    elif all(s == "COMPLETED" for s in statuses):
        new_status = "COMPLETED"

    elif "COMPLETED" in statuses and "PENDING" in statuses:
        new_status = "IN_PROGRESS"

    elif all(s == "CANCELLED" for s in statuses):
        new_status = "CANCELLED"

    elif "PENDING" in statuses:
        new_status = "PENDING"

    else:
        new_status = statuses[0] or "PENDING"

    if command.status != new_status:

        print(
            f"[SYNC] Command {command.command_id}: "
            f"{command.status} -> {new_status}"
        )

        command.status = new_status
        db.session.commit()