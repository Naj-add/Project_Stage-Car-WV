from app.db.database import db


class Reconciliation(db.Model):

    __tablename__ = "reconciliations"

    reconciliation_id = db.Column(
        db.Integer,
        primary_key=True
    )

    operation_id = db.Column(
        db.Integer,
        db.ForeignKey("operations.operation_id"),
        nullable=False,
        unique=True
    )

    expected_weight = db.Column(
        db.Numeric(12, 3),
        nullable=False
    )

    weighed_weight = db.Column(
        db.Numeric(12, 3),
        nullable=False
    )

    difference = db.Column(
        db.Numeric(12, 3),
        nullable=False
    )

    applied_threshold = db.Column(
        db.Numeric(12, 3)
    )

    status = db.Column(
        db.String(30),
        nullable=False
    )

    operation = db.relationship(
        "Operation",
        backref="reconciliation"
    )