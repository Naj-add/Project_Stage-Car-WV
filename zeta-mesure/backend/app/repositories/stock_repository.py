from app.db.database import db

from app.models.stock import Stock
from app.models.stock_movement import StockMovement


def find_all_stocks():

    return (
        Stock.query
        .order_by(
            Stock.section_id,
            Stock.product_id
        )
        .all()
    )


def find_stock(
    section_id,
    product_id
):

    return (
        Stock.query
        .filter_by(
            section_id=section_id,
            product_id=product_id
        )
        .first()
    )


def create_stock(stock):

    db.session.add(stock)

    return stock


def find_all_movements():

    return (
        StockMovement.query
        .order_by(
            StockMovement.created_at.desc(),
            StockMovement.movement_id.desc()
        )
        .all()
    )


def find_movements_by_stock(stock_id):

    return (
        StockMovement.query
        .filter_by(stock_id=stock_id)
        .order_by(
            StockMovement.created_at.desc(),
            StockMovement.movement_id.desc()
        )
        .all()
    )


def create_movement(movement):

    db.session.add(movement)

    return movement