from app.db.database import db


class SectionConfiguration(db.Model):

    __tablename__ = "section_configurations"

    configuration_id = db.Column(
        db.Integer,
        primary_key=True
    )

    section_id = db.Column(
        db.Integer,
        db.ForeignKey("sections.section_id"),
        nullable=False
    )

    configuration_type = db.Column(
        db.String(50),
        nullable=False
    )

    configuration_name = db.Column(
        db.String(150),
        nullable=False
    )

    quantity = db.Column(
        db.Numeric(10, 2),
        nullable=False,
        default=1
    )

    is_required = db.Column(
        db.Integer,
        nullable=False,
        default=1
    )

    details = db.Column(
        db.String(500)
    )

    section = db.relationship(
        "Section",
        backref=db.backref(
            "configurations",
            lazy=True
        )
    )