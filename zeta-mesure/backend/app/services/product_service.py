from app.models.product import Product

from app.repositories.product_repository import (
    find_all_products,
    find_by_id,
    find_by_code,
    create_product,
    update_product,
    delete_product,
)


def get_all_products():

    return find_all_products()


def get_product(product_id):

    return find_by_id(product_id)


def create_new_product(
    code,
    name,
    description=None,
    unit="KG"
):

    existing_product = find_by_code(code)

    if existing_product is not None:
        return None, "Product code already exists"

    product = Product(
        code=code,
        name=name,
        description=description,
        unit=unit
    )

    create_product(product)

    return product, None


def update_existing_product(
    product_id,
    code=None,
    name=None,
    description=None,
    unit=None
):

    product = find_by_id(product_id)

    if product is None:
        return None, "Product not found"

    if code is not None:

        existing_product = find_by_code(code)

        if (
            existing_product is not None
            and existing_product.product_id != product_id
        ):
            return None, "Product code already exists"

        product.code = code

    if name is not None:
        product.name = name

    if description is not None:
        product.description = description

    if unit is not None:
        product.unit = unit

    update_product(product)

    return product, None


def remove_product(product):

    delete_product(product)