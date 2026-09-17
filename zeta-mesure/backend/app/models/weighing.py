from app.db.database import db


class Weighing(db.Model):

    __tablename__ = "weighings"

    weighing_id = db.Column(
        db.Integer,
        primary_key=True
    )

    operation_id = db.Column(
        db.Integer,
        db.ForeignKey("operations.operation_id"),
        nullable=False
    )

    section_id = db.Column(
        db.Integer,
        db.ForeignKey("sections.section_id"),
        nullable=False
    )

    weight = db.Column(
        db.Numeric(12, 3),
        nullable=False
    )

    weighed_at = db.Column(
        db.DateTime
    )

    source_s7 = db.Column(
        db.String(255)
    )

    is_valid = db.Column(
        db.Integer,
        nullable=False,
        default=1
    )

    operation = db.relationship(
        "Operation",
        backref="weighings"
    )

    section = db.relationship(
        "Section",
        backref="weighings"
    )