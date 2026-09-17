from flask import Blueprint, jsonify

from flask_jwt_extended import (
    verify_jwt_in_request
)

from app.services.alert_service import (
    get_all_alerts,
    get_alert,
    handle_alert
)


alert_bp = Blueprint(
    "alerts",
    __name__,
    url_prefix="/api/alerts"
)


@alert_bp.get("")
def get_alerts():

    verify_jwt_in_request()

    alerts = get_all_alerts()

    return jsonify([
        {
            "alert_id": alert.alert_id,
            "operation_id": alert.operation_id,
            "alert_type": alert.alert_type,
            "status": alert.status,
            "created_at":
                alert.created_at.isoformat()
                if alert.created_at else None,
            "handled_by": alert.handled_by
        }
        for alert in alerts
    ]), 200


@alert_bp.get("/<int:alert_id>")
def get_one_alert(alert_id):

    verify_jwt_in_request()

    alert = get_alert(alert_id)

    if alert is None:

        return jsonify({
            "message": "Alert not found"
        }), 404

    return jsonify({
        "alert_id": alert.alert_id,
        "operation_id": alert.operation_id,
        "alert_type": alert.alert_type,
        "status": alert.status,
        "created_at":
            alert.created_at.isoformat()
            if alert.created_at else None,
        "handled_by": alert.handled_by
    }), 200
@alert_bp.put("/<int:alert_id>/handle")
def handle_alert_route(alert_id):

    verify_jwt_in_request()

    try:

        alert = handle_alert(alert_id)

        return jsonify({
            "message": "Alert handled successfully",
            "alert": {
                "alert_id": alert.alert_id,
                "operation_id": alert.operation_id,
                "alert_type": alert.alert_type,
                "status": alert.status,
                "created_at":
                    alert.created_at.isoformat()
                    if alert.created_at else None,
                "handled_by": alert.handled_by
            }
        }), 200

    except ValueError as error:

        return jsonify({
            "message": str(error)
        }), 404

    except Exception as error:

        return jsonify({
            "message": str(error)
        }), 500