from app.db.database import db


class Alert(db.Model):

    __tablename__ = "alerts"

    alert_id = db.Column(
        db.Integer,
        primary_key=True
    )

    operation_id = db.Column(
        db.Integer,
        db.ForeignKey("operations.operation_id"),
        nullable=False
    )

    alert_type = db.Column(
        db.String(50),
        nullable=False
    )

    status = db.Column(
        db.String(30),
        nullable=False,
        default="OPEN"
    )

    created_at = db.Column(
        db.DateTime
    )

    handled_by = db.Column(
        db.Integer,
        db.ForeignKey("app_users.user_id")
    )

    operation = db.relationship(
        "Operation",
        backref="alerts"
    )

    handler = db.relationship(
        "User",
        foreign_keys=[handled_by]
    )