from flask import Blueprint, jsonify, request
from flask_jwt_extended import verify_jwt_in_request

from app.services.transport_incident_service import (
    create_transport_incident,
    get_transport_incidents,
    get_transport_incident,
    give_bo_visa,
    declare_replacement,
    validate_transport_change
)


transport_incident_bp = Blueprint(
    "transport_incidents",
    __name__,
    url_prefix="/api/transport-incidents"
)


def serialize_incident(incident):

    operation = incident.operation
    original_vehicle = operation.vehicle if operation else None
    replacement_vehicle = incident.replacement_vehicle

    return {
        "incident_id": incident.incident_id,
        "operation_id": incident.operation_id,

        "original_vehicle_id": (
            operation.vehicle_id
            if operation else None
        ),

        "original_vehicle_registration": (
            original_vehicle.registration_number
            if original_vehicle else None
        ),

        "replacement_vehicle_id": (
            incident.replacement_vehicle_id
        ),

        "replacement_vehicle_registration": (
            replacement_vehicle.registration_number
            if replacement_vehicle else None
        ),

        "perimeter": incident.perimeter,

        "bo_visa_id": incident.bo_visa_id,

        "bo_validation_id": incident.bo_validation_id,

        "status": incident.status,

        "created_at": (
            incident.created_at.isoformat()
            if incident.created_at else None
        ),

        "visa_at": (
            incident.visa_at.isoformat()
            if incident.visa_at else None
        ),

        "validated_at": (
            incident.validated_at.isoformat()
            if incident.validated_at else None
        )
    }


@transport_incident_bp.post("")
def create_incident_route():

    verify_jwt_in_request()

    try:

        data = request.get_json() or {}

        incident = create_transport_incident(data)

        return jsonify({
            "message": "Transport incident created successfully.",
            "incident": serialize_incident(incident)
        }), 201

    except ValueError as error:

        return jsonify({
            "message": str(error)
        }), 400

    except Exception as error:

        return jsonify({
            "message": str(error)
        }), 500


@transport_incident_bp.get("")
def get_incidents_route():

    verify_jwt_in_request()

    try:

        incidents = get_transport_incidents()

        return jsonify([
            serialize_incident(incident)
            for incident in incidents
        ]), 200

    except Exception as error:

        return jsonify({
            "message": str(error)
        }), 500


@transport_incident_bp.get("/<int:incident_id>")
def get_incident_route(incident_id):

    verify_jwt_in_request()

    incident = get_transport_incident(
        incident_id
    )

    if incident is None:

        return jsonify({
            "message": "Transport incident not found."
        }), 404

    return jsonify(
        serialize_incident(incident)
    ), 200


@transport_incident_bp.post("/<int:incident_id>/visa")
def visa_incident_route(incident_id):

    verify_jwt_in_request()

    try:

        incident = give_bo_visa(
            incident_id
        )

        return jsonify({
            "message": "Breakdown approved by Back Office.",
            "incident": serialize_incident(incident)
        }), 200

    except ValueError as error:

        return jsonify({
            "message": str(error)
        }), 400

    except Exception as error:

        return jsonify({
            "message": str(error)
        }), 500


@transport_incident_bp.post(
    "/<int:incident_id>/replacement"
)
def replacement_route(incident_id):

    verify_jwt_in_request()

    try:

        data = request.get_json() or {}

        incident = declare_replacement(
            incident_id,
            data
        )

        return jsonify({
            "message": "Replacement vehicle declared successfully.",
            "incident": serialize_incident(incident)
        }), 200

    except ValueError as error:

        return jsonify({
            "message": str(error)
        }), 400

    except Exception as error:

        return jsonify({
            "message": str(error)
        }), 500


@transport_incident_bp.post(
    "/<int:incident_id>/validate"
)
def validate_incident_route(incident_id):

    verify_jwt_in_request()

    try:

        incident = validate_transport_change(
            incident_id
        )

        return jsonify({
            "message": "Transport change validated successfully.",
            "incident": serialize_incident(incident)
        }), 200

    except ValueError as error:

        return jsonify({
            "message": str(error)
        }), 400

    except Exception as error:

        return jsonify({
            "message": str(error)
        }), 500