from app.db.database import db


class Event(db.Model):

    __tablename__ = "events"

    event_id = db.Column(
        db.Integer,
        primary_key=True
    )

    operation_id = db.Column(
        db.Integer,
        db.ForeignKey("operations.operation_id"),
        nullable=False
    )

    event_type = db.Column(
        db.String(30),
        nullable=False
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("app_users.user_id"),
        nullable=False
    )

    created_at = db.Column(
        db.DateTime
    )

    operation = db.relationship(
        "Operation",
        backref="events"
    )

    user = db.relationship(
        "User",
        backref="events"
    )