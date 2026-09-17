from app.db.database import db
from app.models.product import Product


def find_all_products():

    return Product.query.order_by(
        Product.product_id
    ).all()


def find_by_id(product_id):

    return Product.query.filter_by(
        product_id=product_id
    ).first()


def find_by_code(code):

    return Product.query.filter_by(
        code=code
    ).first()


def create_product(product):

    db.session.add(product)
    db.session.commit()

    return product


def update_product(product):

    db.session.commit()

    return product


def delete_product(product):

    db.session.delete(product)
    db.session.commit()