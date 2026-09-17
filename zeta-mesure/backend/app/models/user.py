from app.db.database import db


class User(db.Model):

    __tablename__ = "app_users"

    user_id = db.Column(
        db.Integer,
        primary_key=True
    )

    username = db.Column(
        db.String(100),
        nullable=False,
        unique=True
    )

    password_hash = db.Column(
        db.String(255),
        nullable=False
    )

    full_name = db.Column(
        db.String(150)
    )

    email = db.Column(
        db.String(150),
        unique=True
    )

    is_active = db.Column(
        db.Integer,
        nullable=False,
        default=1
    )

    role_id = db.Column(
        db.Integer,
        db.ForeignKey("roles.role_id"),
        nullable=False
    )

    role = db.relationship(
        "Role",
        back_populates="users"
    )