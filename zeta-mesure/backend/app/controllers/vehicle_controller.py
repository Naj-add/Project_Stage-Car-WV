from flask import Blueprint, jsonify, request

from app.services.vehicle_service import (
    get_all_vehicles,
    get_vehicle,
    create_new_vehicle,
    update_existing_vehicle,
    remove_vehicle,
)

from app.utils.authorization import admin_required, role_required


vehicle_bp = Blueprint(
    "vehicles",
    __name__,
    url_prefix="/api/vehicles"
)


# =====================================================
# GET ALL VEHICLES
# =====================================================

@vehicle_bp.get("")
@role_required(2, 3, 3, 5,1)
def get_vehicles():

    vehicles = get_all_vehicles()

    result = []

    for vehicle in vehicles:

        result.append({
            "vehicle_id": vehicle.vehicle_id,
            "registration_number": vehicle.registration_number,
            "vehicle_type": vehicle.vehicle_type,
            "driver_name": vehicle.driver_name
        })

    return jsonify(result), 200


# =====================================================
# GET ONE VEHICLE
# =====================================================

@vehicle_bp.get("/<int:vehicle_id>")
@admin_required()
def get_one_vehicle(vehicle_id):

    vehicle = get_vehicle(vehicle_id)

    if vehicle is None:

        return jsonify({
            "message": "Vehicle not found"
        }), 404

    return jsonify({
        "vehicle_id": vehicle.vehicle_id,
        "registration_number": vehicle.registration_number,
        "vehicle_type": vehicle.vehicle_type,
        "driver_name": vehicle.driver_name
    }), 200


# =====================================================
# CREATE VEHICLE
# =====================================================

@vehicle_bp.post("")
@admin_required()
def create_vehicle():

    data = request.get_json()

    if not data:

        return jsonify({
            "message": "Request body is required"
        }), 400

    registration_number = data.get(
        "registration_number"
    )

    vehicle_type = data.get(
        "vehicle_type"
    )

    driver_name = data.get(
        "driver_name"
    )

    if not registration_number:

        return jsonify({
            "message": "Registration number is required"
        }), 400

    vehicle, error = create_new_vehicle(
        registration_number=registration_number,
        vehicle_type=vehicle_type,
        driver_name=driver_name
    )

    if error:

        return jsonify({
            "message": error
        }), 400

    return jsonify({
        "message": "Vehicle created successfully",
        "vehicle": {
            "vehicle_id": vehicle.vehicle_id,
            "registration_number": vehicle.registration_number,
            "vehicle_type": vehicle.vehicle_type,
            "driver_name": vehicle.driver_name
        }
    }), 201


# =====================================================
# UPDATE VEHICLE
# =====================================================

@vehicle_bp.put("/<int:vehicle_id>")
@admin_required()
def update_vehicle(vehicle_id):

    data = request.get_json()

    if not data:

        return jsonify({
            "message": "Request body is required"
        }), 400

    registration_number = data.get(
        "registration_number"
    )

    vehicle_type = data.get(
        "vehicle_type"
    )

    driver_name = data.get(
        "driver_name"
    )

    vehicle, error = update_existing_vehicle(
        vehicle_id=vehicle_id,
        registration_number=registration_number,
        vehicle_type=vehicle_type,
        driver_name=driver_name
    )

    if error:

        status_code = 404 if error == "Vehicle not found" else 400

        return jsonify({
            "message": error
        }), status_code

    return jsonify({
        "message": "Vehicle updated successfully",
        "vehicle": {
            "vehicle_id": vehicle.vehicle_id,
            "registration_number": vehicle.registration_number,
            "vehicle_type": vehicle.vehicle_type,
            "driver_name": vehicle.driver_name
        }
    }), 200


# =====================================================
# DELETE VEHICLE
# =====================================================

@vehicle_bp.delete("/<int:vehicle_id>")
@admin_required()
def delete_vehicle(vehicle_id):

    vehicle = get_vehicle(vehicle_id)

    if vehicle is None:

        return jsonify({
            "message": "Vehicle not found"
        }), 404

    remove_vehicle(vehicle)

    return jsonify({
        "message": "Vehicle deleted successfully"
    }), 200