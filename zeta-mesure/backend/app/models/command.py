from app.db.database import db


class Command(db.Model):

    __tablename__ = "commands"

    command_id = db.Column(
        db.Integer,
        primary_key=True
    )

    client_id = db.Column(
        db.Integer,
        db.ForeignKey("clients.client_id"),
        nullable=False
    )

    operation_type = db.Column(
        db.String(30),
        nullable=False
    )

    status = db.Column(
        db.String(30),
        nullable=False,
        default="PENDING"
    )

    created_at = db.Column(
        db.DateTime
    )

    client = db.relationship(
        "Client",
        backref="commands"
    )