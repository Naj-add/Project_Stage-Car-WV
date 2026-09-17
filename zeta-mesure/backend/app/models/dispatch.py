from app.db.database import db


class Dispatch(db.Model):

    __tablename__ = "dispatches"

    dispatch_id = db.Column(
        db.Integer,
        primary_key=True
    )

    command_id = db.Column(
        db.Integer,
        db.ForeignKey("commands.command_id"),
        nullable=False
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("app_users.user_id"),
        nullable=False
    )

    assigned_at = db.Column(
        db.DateTime
    )

    command = db.relationship(
        "Command",
        backref="dispatches"
    )

    user = db.relationship(
        "User",
        backref="dispatches"
    )