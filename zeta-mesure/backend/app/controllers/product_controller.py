from flask import Blueprint, jsonify, request

from app.services.product_service import (
    get_all_products,
    get_product,
    create_new_product,
    update_existing_product,
    remove_product,
)

from app.utils.authorization import admin_required , role_required


product_bp = Blueprint(
    "products",
    __name__,
    url_prefix="/api/products"
)


# =====================================================
# GET ALL PRODUCTS
# =====================================================

@product_bp.get("")

@role_required(2,3,4,5)
def get_products():

    products = get_all_products()

    result = []

    for product in products:

        result.append({
            "product_id": product.product_id,
            "code": product.code,
            "name": product.name,
            "description": product.description,
            "unit": product.unit
        })

    return jsonify(result), 200


# =====================================================
# GET ONE PRODUCT
# =====================================================

@product_bp.get("/<int:product_id>")
@role_required(2,3,4,5)

def get_one_product(product_id):

    product = get_product(product_id)

    if product is None:

        return jsonify({
            "message": "Product not found"
        }), 404

    return jsonify({
        "product_id": product.product_id,
        "code": product.code,
        "name": product.name,
        "description": product.description,
        "unit": product.unit
    }), 200


# =====================================================
# CREATE PRODUCT
# =====================================================

@product_bp.post("")
@admin_required()
def create_product():

    data = request.get_json()

    if not data:

        return jsonify({
            "message": "Request body is required"
        }), 400

    code = data.get("code")
    name = data.get("name")
    description = data.get("description")
    unit = data.get("unit", "KG")

    if not code:

        return jsonify({
            "message": "Product code is required"
        }), 400

    if not name:

        return jsonify({
            "message": "Product name is required"
        }), 400

    product, error = create_new_product(
        code=code,
        name=name,
        description=description,
        unit=unit
    )

    if error:

        return jsonify({
            "message": error
        }), 400

    return jsonify({
        "message": "Product created successfully",
        "product": {
            "product_id": product.product_id,
            "code": product.code,
            "name": product.name,
            "description": product.description,
            "unit": product.unit
        }
    }), 201


# =====================================================
# UPDATE PRODUCT
# =====================================================

@product_bp.put("/<int:product_id>")
@admin_required()
def update_product(product_id):

    data = request.get_json()

    if not data:

        return jsonify({
            "message": "Request body is required"
        }), 400

    product, error = update_existing_product(
        product_id=product_id,
        code=data.get("code"),
        name=data.get("name"),
        description=data.get("description"),
        unit=data.get("unit")
    )

    if error:

        status_code = (
            404
            if error == "Product not found"
            else 400
        )

        return jsonify({
            "message": error
        }), status_code

    return jsonify({
        "message": "Product updated successfully",
        "product": {
            "product_id": product.product_id,
            "code": product.code,
            "name": product.name,
            "description": product.description,
            "unit": product.unit
        }
    }), 200


# =====================================================
# DELETE PRODUCT
# =====================================================

@product_bp.delete("/<int:product_id>")
@admin_required()
def delete_product(product_id):

    product = get_product(product_id)

    if product is None:

        return jsonify({
            "message": "Product not found"
        }), 404

    remove_product(product)

    return jsonify({
        "message": "Product deleted successfully"
    }), 200