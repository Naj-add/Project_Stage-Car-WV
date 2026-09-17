from datetime import datetime

from app.models.event import Event

from app.repositories.event_repository import (
    create_event,
    find_events_by_operation
)


def record_event(
    operation_id,
    event_type,
    user_id
):

    event = Event(

        operation_id=operation_id,

        event_type=event_type,

        user_id=user_id,

        created_at=datetime.now()
    )

    return create_event(event)


def get_operation_events(
    operation_id
):

    return find_events_by_operation(
        operation_id
    )