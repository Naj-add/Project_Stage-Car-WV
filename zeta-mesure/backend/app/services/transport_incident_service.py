from datetime import datetime

from flask_jwt_extended import get_jwt_identity

from app.models.operation import Operation
from app.models.vehicle import Vehicle
from app.models.transport_incident import TransportIncident

from app.repositories.transport_incident_repository import (
    create_incident,
    find_incident,
    find_incidents,
    update_incident
)

from app.schemas.transport_incident_schema import (
    validate_incident_creation,
    validate_replacement
)


def create_transport_incident(data):

    operation_id = validate_incident_creation(data)

    operation = Operation.query.filter_by(
        operation_id=operation_id
    ).first()

    if operation is None:
        raise ValueError("Operation not found.")

    # Avoid creating multiple OPEN incidents
    # for the same operation.
    existing = TransportIncident.query.filter(
        TransportIncident.operation_id == operation_id,
        TransportIncident.status.in_([
            "OPEN",
            "VISA_BO",
            "REPLACEMENT_DECLARED"
        ])
    ).first()

    if existing:
        return existing

    incident = TransportIncident(
        operation_id=operation_id,
        status="OPEN",
        created_at=datetime.now()
    )

    return create_incident(incident)


def get_transport_incidents():

    return find_incidents()


def get_transport_incident(incident_id):

    return find_incident(incident_id)


def give_bo_visa(incident_id):

    incident = find_incident(incident_id)

    if incident is None:
        raise ValueError("Transport incident not found.")

    if incident.status != "OPEN":
        raise ValueError(
            "Only an OPEN incident can receive a BO visa."
        )

    user_id = get_jwt_identity()

    incident.bo_visa_id = int(user_id)
    incident.visa_at = datetime.now()
    incident.status = "VISA_BO"

    return update_incident(incident)


def declare_replacement(incident_id, data):

    incident = find_incident(incident_id)

    if incident is None:
        raise ValueError("Transport incident not found.")

    if incident.status != "VISA_BO":
        raise ValueError(
            "The BO visa must be given before declaring a replacement."
        )

    replacement_vehicle_id, perimeter = validate_replacement(data)

    vehicle = Vehicle.query.filter_by(
        vehicle_id=replacement_vehicle_id
    ).first()

    if vehicle is None:
        raise ValueError("Replacement vehicle not found.")

    # Do not allow the same vehicle as the original vehicle.
    if vehicle.vehicle_id == incident.operation.vehicle_id:
        raise ValueError(
            "The replacement vehicle must be different "
            "from the original vehicle."
        )

    incident.replacement_vehicle_id = (
        replacement_vehicle_id
    )

    incident.perimeter = perimeter

    incident.status = "REPLACEMENT_DECLARED"

    return update_incident(incident)


def validate_transport_change(incident_id):

    incident = find_incident(incident_id)

    if incident is None:
        raise ValueError("Transport incident not found.")

    if incident.status != "REPLACEMENT_DECLARED":
        raise ValueError(
            "A replacement must be declared before validation."
        )

    user_id = get_jwt_identity()

    incident.bo_validation_id = int(user_id)
    incident.validated_at = datetime.now()
    incident.status = "VALIDATED"

    return update_incident(incident)