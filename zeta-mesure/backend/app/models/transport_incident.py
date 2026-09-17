from app.db.database import db


class TransportIncident(db.Model):

    __tablename__ = "transport_incidents"

    incident_id = db.Column(
        db.Integer,
        primary_key=True
    )

    operation_id = db.Column(
        db.Integer,
        db.ForeignKey("operations.operation_id"),
        nullable=False
    )

    perimeter = db.Column(
        db.String(20),
        nullable=True
    )

    replacement_vehicle_id = db.Column(
        db.Integer,
        db.ForeignKey("vehicles.vehicle_id"),
        nullable=True
    )

    bo_visa_id = db.Column(
        db.Integer,
        db.ForeignKey("app_users.user_id"),
        nullable=True
    )

    bo_validation_id = db.Column(
        db.Integer,
        db.ForeignKey("app_users.user_id"),
        nullable=True
    )

    status = db.Column(
        db.String(30),
        nullable=False,
        default="OPEN"
    )

    created_at = db.Column(
        db.DateTime
    )

    visa_at = db.Column(
        db.DateTime,
        nullable=True
    )

    validated_at = db.Column(
        db.DateTime,
        nullable=True
    )

    operation = db.relationship(
        "Operation",
        backref="transport_incidents"
    )

    replacement_vehicle = db.relationship(
        "Vehicle",
        foreign_keys=[replacement_vehicle_id],
        backref="replacement_incidents"
    )

    bo_visa = db.relationship(
        "User",
        foreign_keys=[bo_visa_id]
    )

    bo_validation = db.relationship(
        "User",
        foreign_keys=[bo_validation_id]
    )