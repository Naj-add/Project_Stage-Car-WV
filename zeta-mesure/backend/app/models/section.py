from app.db.database import db


class Section(db.Model):

    __tablename__ = "sections"

    section_id = db.Column(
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

    is_active = db.Column(
        db.Integer,
        nullable=False,
        default=1
    )