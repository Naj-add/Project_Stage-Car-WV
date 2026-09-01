from app.db.database import db


class Product(db.Model):

    __tablename__ = "products"

    product_id = db.Column(
        db.Integer,
        primary_key=True
    )

    code = db.Column(
        db.String(50),
        nullable=False,
        unique=True
    )

    name = db.Column(
        db.String(150),
        nullable=False
    )

    description = db.Column(
        db.String(255)
    )

    unit = db.Column(
        db.String(20),
        nullable=False,
        default="KG"
    )