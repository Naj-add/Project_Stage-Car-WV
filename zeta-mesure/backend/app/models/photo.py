from app.db.database import db


class Photo(db.Model):

    __tablename__ = "photos"

    photo_id = db.Column(
        db.Integer,
        primary_key=True
    )

    operation_id = db.Column(
        db.Integer,
        db.ForeignKey("operations.operation_id"),
        nullable=False
    )

    photo_type = db.Column(
        db.String(20),
        nullable=False
    )

    path = db.Column(
        db.String(500),
        nullable=False
    )

    captured_at = db.Column(
        db.DateTime
    )

    operation = db.relationship(
        "Operation",
        backref="photos"
    )