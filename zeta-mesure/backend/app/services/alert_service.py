from datetime import datetime

from flask_jwt_extended import get_jwt_identity

from app.models.alert import Alert

from app.repositories.alert_repository import (
    create_alert,
    find_alert_by_operation_and_type,
    find_alerts,
    find_alert
)


def create_weight_discrepancy_alert(
    operation_id
):

    existing = (
        find_alert_by_operation_and_type(
            operation_id,
            "WEIGHT_DISCREPANCY"
        )
    )

    if existing:
        return existing

    alert = Alert(
        operation_id=operation_id,
        alert_type="WEIGHT_DISCREPANCY",
        status="OPEN",
        created_at=datetime.now()
    )

    return create_alert(
        alert
    )


def get_all_alerts():

    return find_alerts()


def get_alert(alert_id):

    return find_alert(
        alert_id
    )


def handle_alert(alert_id):

    alert = find_alert(alert_id)

    if alert is None:
        raise ValueError("Alert not found.")

    if alert.status == "HANDLED":
        return alert

    user_id = get_jwt_identity()

    alert.status = "HANDLED"
    alert.handled_by = int(user_id)

    from app.db.database import db

    db.session.commit()

    return alert