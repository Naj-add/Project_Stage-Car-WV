from app.db.database import db


class Vehicle(db.Model):

    __tablename__ = "vehicles"

    vehicle_id = db.Column(
        db.Integer,
        primary_key=True
    )

    registration_number = db.Column(
        db.String(30),
        nullable=False,
        unique=True
    )

    vehicle_type = db.Column(
        db.String(50)
    )

    driver_name = db.Column(
        db.String(150)
    )