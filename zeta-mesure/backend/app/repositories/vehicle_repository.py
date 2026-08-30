from app.db.database import db
from app.models.vehicle import Vehicle


def find_all_vehicles():

    return Vehicle.query.order_by(
        Vehicle.vehicle_id
    ).all()


def find_by_id(vehicle_id):

    return Vehicle.query.filter_by(
        vehicle_id=vehicle_id
    ).first()


def find_by_registration_number(registration_number):

    return Vehicle.query.filter_by(
        registration_number=registration_number
    ).first()


def create_vehicle(vehicle):

    db.session.add(vehicle)
    db.session.commit()

    return vehicle


def update_vehicle(vehicle):

    db.session.commit()

    return vehicle


def delete_vehicle(vehicle):

    db.session.delete(vehicle)
    db.session.commit()