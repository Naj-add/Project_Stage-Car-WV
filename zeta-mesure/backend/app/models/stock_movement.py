from app.db.database import db


class StockMovement(db.Model):

    __tablename__ = "stock_movements"

    movement_id = db.Column(
        db.Integer,
        primary_key=True
    )

    stock_id = db.Column(
        db.Integer,
        db.ForeignKey("stocks.stock_id"),
        nullable=False
    )

    movement_type = db.Column(
        db.String(20),
        nullable=False
    )

    quantity = db.Column(
        db.Numeric(12, 3),
        nullable=False
    )

    reason = db.Column(
        db.String(255)
    )

    created_at = db.Column(
        db.DateTime,
        nullable=False
    )

    created_by = db.Column(
        db.Integer,
        db.ForeignKey("app_users.user_id")
    )

    user = db.relationship(
        "User",
        foreign_keys=[created_by]
    )