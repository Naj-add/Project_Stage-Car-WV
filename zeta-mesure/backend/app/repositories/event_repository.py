from app.db.database import db

from app.models.event import Event


def create_event(event):

    db.session.add(event)

    db.session.commit()

    return event


def find_events_by_operation(
    operation_id
):

    return (
        Event.query
        .filter_by(
            operation_id=operation_id
        )
        .order_by(
            Event.created_at.asc()
        )
        .all()
    )