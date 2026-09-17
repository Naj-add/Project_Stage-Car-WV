VALID_PERIMETERS = {
    "COMPLET",
    "TETE",
    "REMORQUE"
}


def validate_incident_creation(data):

    operation_id = data.get("operation_id")

    if operation_id is None:
        raise ValueError("operation_id is required.")

    try:
        operation_id = int(operation_id)
    except (TypeError, ValueError):
        raise ValueError("operation_id must be an integer.")

    return operation_id


def validate_replacement(data):

    replacement_vehicle_id = data.get("replacement_vehicle_id")
    perimeter = data.get("perimeter")

    if replacement_vehicle_id is None:
        raise ValueError("replacement_vehicle_id is required.")

    if perimeter is None:
        raise ValueError("perimeter is required.")

    try:
        replacement_vehicle_id = int(replacement_vehicle_id)
    except (TypeError, ValueError):
        raise ValueError(
            "replacement_vehicle_id must be an integer."
        )

    perimeter = str(perimeter).upper()

    if perimeter not in VALID_PERIMETERS:
        raise ValueError(
            "perimeter must be COMPLET, TETE or REMORQUE."
        )

    return replacement_vehicle_id, perimeter