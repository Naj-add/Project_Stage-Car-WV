from app.models.reconciliation import Reconciliation

from app.models.operation import Operation
from app.models.command_line import CommandLine
from app.models.weighing import Weighing
from app.models.threshold import Threshold

from app.repositories.reconciliation_repository import (
    create_reconciliation,
    find_by_operation,
    get_reconciliation_by_operation
)


def reconcile_operation(operation_id):

    # -----------------------------------------
    # Existing reconciliation
    # -----------------------------------------

    existing = find_by_operation(
        operation_id
    )

    if existing:
        return existing

    # -----------------------------------------
    # Operation
    # -----------------------------------------

    operation = (
        Operation.query
        .filter_by(
            operation_id=operation_id
        )
        .first()
    )

    if operation is None:

        raise ValueError(
            "Operation not found."
        )

    # -----------------------------------------
    # Command lines
    # -----------------------------------------

    command_lines = (
        CommandLine.query
        .filter_by(
            command_id=operation.command_id
        )
        .all()
    )

    if not command_lines:

        raise ValueError(
            "No command lines found."
        )

    # -----------------------------------------
    # Expected weight
    # -----------------------------------------

    expected_weight = sum(

        float(line.expected_weight)

        for line in command_lines

    )

    # -----------------------------------------
    # Actual weighed weight
    # -----------------------------------------

    weighings = (
        Weighing.query
        .filter_by(
            operation_id=operation_id,
            is_valid=1
        )
        .all()
    )

    if not weighings:

        raise ValueError(
            "No valid weighings found."
        )

    weighed_weight = sum(

        float(weighing.weight)

        for weighing in weighings

    )

    # -----------------------------------------
    # Threshold
    # -----------------------------------------

    thresholds = []

    for line in command_lines:

        threshold = (
            Threshold.query
            .filter_by(
                product_id=line.product_id
            )
            .first()
        )

        if threshold:

            thresholds.append(
                float(threshold.threshold_kg)
            )

    # -----------------------------------------
    # Threshold must be configured
    # -----------------------------------------

    if not thresholds:

        raise ValueError(
            "No threshold configured for the operation products."
        )

    # Use the largest applicable threshold
    applied_threshold = max(thresholds)

    # -----------------------------------------
    # Difference
    # -----------------------------------------

    difference = (
        weighed_weight -
        expected_weight
    )

    # -----------------------------------------
    # Status
    # -----------------------------------------

    if abs(difference) <= applied_threshold:

        status = "OK"

    else:

        status = "DISCREPANCY"

    # -----------------------------------------
    # Save reconciliation
    # -----------------------------------------

    reconciliation = Reconciliation(

        operation_id=operation_id,

        expected_weight=expected_weight,

        weighed_weight=weighed_weight,

        difference=difference,

        applied_threshold=applied_threshold,

        status=status
    )

    return create_reconciliation(
        reconciliation
    )


def get_operation_reconciliation(operation_id):

    return get_reconciliation_by_operation(
        operation_id
    )