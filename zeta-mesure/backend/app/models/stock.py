from app.db.database import db


class Stock(db.Model):

    __tablename__ = "stocks"

    stock_id = db.Column(
        db.Integer,
        primary_key=True
    )

    section_id = db.Column(
        db.Integer,
        db.ForeignKey("sections.section_id"),
        nullable=False
    )

    product_id = db.Column(
        db.Integer,
        db.ForeignKey("products.product_id"),
        nullable=False
    )

    quantity = db.Column(
        db.Numeric(12, 3),
        nullable=False,
        default=0
    )

    updated_at = db.Column(
        db.DateTime,
        nullable=False
    )

    section = db.relationship(
        "Section",
        backref="stocks"
    )

    product = db.relationship(
        "Product",
        backref="stocks"
    )

    movements = db.relationship(
        "StockMovement",
        backref="stock",
        order_by="StockMovement.created_at.desc()"
    )