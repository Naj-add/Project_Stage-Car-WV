from app.db.database import db


class CommandLine(db.Model):

    __tablename__ = "command_lines"

    command_line_id = db.Column(
        db.Integer,
        primary_key=True
    )

    command_id = db.Column(
        db.Integer,
        db.ForeignKey("commands.command_id"),
        nullable=False
    )

    product_id = db.Column(
        db.Integer,
        db.ForeignKey("products.product_id"),
        nullable=False
    )

    expected_weight = db.Column(
        db.Numeric(12, 3),
        nullable=False
    )

    command = db.relationship(
        "Command",
        backref="lines"
    )

    product = db.relationship(
        "Product",
        backref="command_lines"
    )