from app.db.database import db


class Operation(db.Model):

    __tablename__ = "operations"

    operation_id = db.Column(
        db.Integer,
        primary_key=True
    )

    command_id = db.Column(
        db.Integer,
        db.ForeignKey("commands.command_id"),
        nullable=False
    )

    vehicle_id = db.Column(
        db.Integer,
        db.ForeignKey("vehicles.vehicle_id"),
        nullable=False
    )

    beneficiary_client_id = db.Column(
        db.Integer,
        db.ForeignKey("clients.client_id"),
        nullable=True
    )

    operation_type = db.Column(
        db.String(50),
        nullable=False
    )

    status = db.Column(
        db.String(30),
        nullable=False,
        default="PENDING"
    )

    started_at = db.Column(
        db.DateTime
    )

    finished_at = db.Column(
        db.DateTime
    )

    command = db.relationship(
        "Command",
        backref="operations"
    )

    vehicle = db.relationship(
        "Vehicle",
        backref="operations"
    )

    beneficiary_client = db.relationship(
        "Client",
        backref="beneficiary_operations"
    )