from app.db.database import db


class SectionProduct(db.Model):

    __tablename__ = "section_products"

    section_product_id = db.Column(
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

    section = db.relationship(
        "Section",
        backref=db.backref(
            "section_products",
            lazy=True
        )
    )

    product = db.relationship(
        "Product",
        backref=db.backref(
            "section_products",
            lazy=True
        )
    )