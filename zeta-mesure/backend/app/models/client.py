from app.db.database import db


class Client(db.Model):

    __tablename__ = "clients"

    client_id = db.Column(
        db.Integer,
        primary_key=True
    )

    name = db.Column(
        db.String(150),
        nullable=False
    )

    email = db.Column(
        db.String(150)
    )

    phone = db.Column(
        db.String(30)
    )

    address = db.Column(
        db.String(255)
    )