from app.models.vehicle import Vehicle

from app.repositories.vehicle_repository import (
    find_all_vehicles,
    find_by_id,
    find_by_registration_number,
    create_vehicle,
    update_vehicle,
    delete_vehicle,
)


def get_all_vehicles():

    return find_all_vehicles()


def get_vehicle(vehicle_id):

    return find_by_id(vehicle_id)


def create_new_vehicle(
    registration_number,
    vehicle_type=None,
    driver_name=None
):

    existing_vehicle = find_by_registration_number(
        registration_number
    )

    if existing_vehicle is not None:
        return None, "Registration number already exists"

    vehicle = Vehicle(
        registration_number=registration_number,
        vehicle_type=vehicle_type,
        driver_name=driver_name
    )

    create_vehicle(vehicle)

    return vehicle, None


def update_existing_vehicle(
    vehicle_id,
    registration_number=None,
    vehicle_type=None,
    driver_name=None
):

    vehicle = find_by_id(vehicle_id)

    if vehicle is None:
        return None, "Vehicle not found"

    if registration_number is not None:

        existing_vehicle = find_by_registration_number(
            registration_number
        )

        if (
            existing_vehicle is not None
            and existing_vehicle.vehicle_id != vehicle_id
        ):
            return None, "Registration number already exists"

        vehicle.registration_number = registration_number

    if vehicle_type is not None:
        vehicle.vehicle_type = vehicle_type

    if driver_name is not None:
        vehicle.driver_name = driver_name

    update_vehicle(vehicle)

    return vehicle, None


def remove_vehicle(vehicle):

    delete_vehicle(vehicle)