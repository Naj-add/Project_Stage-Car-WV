from datetime import datetime

from app.models.weighing import Weighing

from app.repositories.weighing_repository import (
    create_weighing as repository_create_weighing,
    find_weighings_by_operation
)


def get_operation_weighings(operation_id):

    return find_weighings_by_operation(
        operation_id
    )


def record_weighing(
    operation_id,
    section_id,
    weight,
    source_s7=None
):

    weighing = Weighing(

        operation_id=operation_id,

        section_id=section_id,

        weight=weight,

        weighed_at=datetime.now(),

        source_s7=source_s7,

        is_valid=1
    )

    return repository_create_weighing(
        weighing
    )


def save_validated_weighing(
    operation_id,
    section_id,
    weight,
    source_s7
):

    # Prevent duplicate weighing
    # if the agent clicks Validate twice.

    existing = (
        Weighing.query
        .filter_by(
            operation_id=operation_id,
            section_id=section_id,
            is_valid=1
        )
        .first()
    )

    if existing:

        return existing

    return record_weighing(

        operation_id=operation_id,

        section_id=section_id,

        weight=weight,

        source_s7=source_s7
    )


def create_weighing(
    operation_id,
    section_id,
    weight,
    source_s7=None
):

    return record_weighing(

        operation_id=operation_id,

        section_id=section_id,

        weight=weight,

        source_s7=source_s7
    )