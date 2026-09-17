from app.db.database import db

from app.models.alert import Alert


def create_alert(alert):

    db.session.add(alert)

    db.session.commit()

    return alert


def find_alert_by_operation_and_type(
    operation_id,
    alert_type
):

    return (
        Alert.query
        .filter_by(
            operation_id=operation_id,
            alert_type=alert_type
        )
        .first()
    )


def find_alerts():

    return (
        Alert.query
        .order_by(
            Alert.alert_id.desc()
        )
        .all()
    )


def find_alert(alert_id):

    return (
        Alert.query
        .filter_by(
            alert_id=alert_id
        )
        .first()
    )