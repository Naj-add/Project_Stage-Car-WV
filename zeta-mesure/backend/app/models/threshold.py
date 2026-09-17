from app.db.database import db


class Threshold(db.Model):

    __tablename__ = "thresholds"

    threshold_id = db.Column(
        db.Integer,
        primary_key=True
    )

    product_id = db.Column(
        db.Integer,
        db.ForeignKey("products.product_id"),
        nullable=False,
        unique=True
    )

    threshold_kg = db.Column(
        db.Numeric(12, 3),
        nullable=False
    )

    product = db.relationship(
        "Product",
        backref="threshold"
    )