from flask import Blueprint, jsonify, request

from flask_jwt_extended import (
    verify_jwt_in_request,
    get_jwt_identity
)

from app.services.stock_service import (
    get_all_stocks,
    get_stock,
    get_all_stock_movements,
    get_stock_movements,
    apply_stock_movement,
    initialize_stock,
    apply_reconciliation_to_stock
)
from app.db.database import db
from app.models.reconciliation import Reconciliation

stock_bp = Blueprint(
    "stocks",
    __name__,
    url_prefix="/api/stocks"
)


# ============================================================
# GET CURRENT STOCK
# ============================================================

@stock_bp.get("")
def get_stocks():

    verify_jwt_in_request()

    try:

        stocks = get_all_stocks()

        result = []

        for stock in stocks:

            result.append({

                "stock_id":
                    stock.stock_id,

                "section_id":
                    stock.section_id,

                "section_code":
                    stock.section.code
                    if stock.section else None,

                "section_name":
                    stock.section.name
                    if stock.section else None,

                "product_id":
                    stock.product_id,

                "product_code":
                    stock.product.code
                    if stock.product else None,

                "product_name":
                    stock.product.name
                    if stock.product else None,

                "unit":
                    stock.product.unit
                    if stock.product else "KG",

                "quantity":
                    float(stock.quantity),

                "updated_at":
                    stock.updated_at.isoformat()
                    if stock.updated_at
                    else None

            })

        return jsonify(result), 200

    except Exception as error:

        return jsonify({
            "message": str(error)
        }), 500


# ============================================================
# GET ONE STOCK
# ============================================================

@stock_bp.get(
    "/section/<int:section_id>/product/<int:product_id>"
)
def get_one_stock(
    section_id,
    product_id
):

    verify_jwt_in_request()

    try:

        stock = get_stock(
            section_id,
            product_id
        )

        if stock is None:

            return jsonify({
                "message": "Stock not found"
            }), 404

        return jsonify({

            "stock_id":
                stock.stock_id,

            "section_id":
                stock.section_id,

            "section_code":
                stock.section.code
                if stock.section else None,

            "section_name":
                stock.section.name
                if stock.section else None,

            "product_id":
                stock.product_id,

            "product_code":
                stock.product.code
                if stock.product else None,

            "product_name":
                stock.product.name
                if stock.product else None,

            "quantity":
                float(stock.quantity),

            "updated_at":
                stock.updated_at.isoformat()
                if stock.updated_at
                else None

        }), 200

    except Exception as error:

        return jsonify({
            "message": str(error)
        }), 500


# ============================================================
# GET ALL MOVEMENTS
# ============================================================

@stock_bp.get("/movements")
def get_movements():

    verify_jwt_in_request()

    try:

        movements = get_all_stock_movements()

        result = []

        for movement in movements:

            stock = movement.stock

            result.append({

                "movement_id":
                    movement.movement_id,

                "stock_id":
                    movement.stock_id,

                "movement_type":
                    movement.movement_type,

                "quantity":
                    float(movement.quantity),

                "reason":
                    movement.reason,

                "created_at":
                    movement.created_at.isoformat()
                    if movement.created_at
                    else None,

                "created_by":
                    movement.created_by,

                "user_name":
                    (
                        movement.user.username
                        if movement.user
                        else None
                    ),

                "section_id":
                    stock.section_id
                    if stock else None,

                "section_code":
                    (
                        stock.section.code
                        if stock and stock.section
                        else None
                    ),

                "section_name":
                    (
                        stock.section.name
                        if stock and stock.section
                        else None
                    ),

                "product_id":
                    stock.product_id
                    if stock else None,

                "product_code":
                    (
                        stock.product.code
                        if stock and stock.product
                        else None
                    ),

                "product_name":
                    (
                        stock.product.name
                        if stock and stock.product
                        else None
                    )

            })

        return jsonify(result), 200

    except Exception as error:

        return jsonify({
            "message": str(error)
        }), 500


# ============================================================
# GET MOVEMENTS FOR ONE STOCK
# ============================================================

@stock_bp.get(
    "/<int:stock_id>/movements"
)
def get_stock_movement_history(stock_id):

    verify_jwt_in_request()

    try:

        movements = get_stock_movements(
            stock_id
        )

        return jsonify([

            {
                "movement_id":
                    movement.movement_id,

                "stock_id":
                    movement.stock_id,

                "movement_type":
                    movement.movement_type,

                "quantity":
                    float(movement.quantity),

                "reason":
                    movement.reason,

                "created_at":
                    movement.created_at.isoformat()
                    if movement.created_at
                    else None,

                "created_by":
                    movement.created_by,

                "user_name":
                    (
                        movement.user.username
                        if movement.user
                        else None
                    )

            }

            for movement in movements

        ]), 200

    except Exception as error:

        return jsonify({
            "message": str(error)
        }), 500


# ============================================================
# APPLY STOCK MOVEMENT
# ============================================================

@stock_bp.post("/movement")
def create_stock_movement():

    verify_jwt_in_request()

    data = request.get_json(
        silent=True
    ) or {}

    required = [
        "section_id",
        "product_id",
        "movement_type",
        "quantity"
    ]

    for field in required:

        if data.get(field) is None:

            return jsonify({
                "message":
                    f"{field} is required"
            }), 400

    try:

        section_id = int(
            data["section_id"]
        )

        product_id = int(
            data["product_id"]
        )

        movement_type = str(
            data["movement_type"]
        ).upper()

        quantity = float(
            data["quantity"]
        )

        reason = data.get(
            "reason"
        )

        user_id = int(
            get_jwt_identity()
        )

        stock, movement = apply_stock_movement(

            section_id=section_id,

            product_id=product_id,

            movement_type=movement_type,

            quantity=quantity,

            reason=reason,

            user_id=user_id

        )

        return jsonify({

            "message":
                "Stock movement recorded successfully",

            "stock": {

                "stock_id":
                    stock.stock_id,

                "section_id":
                    stock.section_id,

                "product_id":
                    stock.product_id,

                "quantity":
                    float(stock.quantity),

                "updated_at":
                    stock.updated_at.isoformat()

            },

            "movement": {

                "movement_id":
                    movement.movement_id,

                "movement_type":
                    movement.movement_type,

                "quantity":
                    float(movement.quantity),

                "reason":
                    movement.reason,

                "created_by":
                    movement.created_by,

                "created_at":
                    movement.created_at.isoformat()

            }

        }), 201

    except Exception as error:

        from app.db.database import db

        db.session.rollback()

        return jsonify({
            "message": str(error)
        }), 400


# ============================================================
# INITIALIZE STOCK
# ============================================================

@stock_bp.post("/initialize")
def initialize_stock_route():

    verify_jwt_in_request()

    data = request.get_json(
        silent=True
    ) or {}

    required = [
        "section_id",
        "product_id",
        "quantity"
    ]

    for field in required:

        if data.get(field) is None:

            return jsonify({
                "message":
                    f"{field} is required"
            }), 400

    try:

        user_id = int(
            get_jwt_identity()
        )

        stock = initialize_stock(

            section_id=int(
                data["section_id"]
            ),

            product_id=int(
                data["product_id"]
            ),

            quantity=float(
                data["quantity"]
            ),

            user_id=user_id

        )

        return jsonify({

            "message":
                "Stock initialized successfully",

            "stock_id":
                stock.stock_id,

            "section_id":
                stock.section_id,

            "product_id":
                stock.product_id,

            "quantity":
                float(stock.quantity)

        }), 201

    except Exception as error:

        from app.db.database import db

        db.session.rollback()

        return jsonify({
            "message": str(error)
        }), 400

@stock_bp.post("/apply-operation/<int:operation_id>")
def apply_operation_stock(operation_id):

    verify_jwt_in_request()

    user_id = int(get_jwt_identity())

    reconciliation = Reconciliation.query.filter_by(
        operation_id=operation_id
    ).first()

    if reconciliation is None:
        return jsonify({
            "message": "Reconciliation not found."
        }), 404

    try:

        updates = apply_reconciliation_to_stock(
            operation_id=operation_id,
            reconciliation=reconciliation,
            user_id=user_id
        )

        # Commit stock + movement changes
        db.session.commit()

        return jsonify({
            "message": "Stock updated successfully.",
            "operation_id": operation_id,
            "reconciliation_status": reconciliation.status,
            "stock_updates": updates
        }), 200

    except Exception as error:

        db.session.rollback()

        return jsonify({
            "message": str(error)
        }), 400