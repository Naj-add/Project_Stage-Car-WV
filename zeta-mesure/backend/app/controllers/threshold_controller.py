from flask import Blueprint, jsonify, request
from flask_jwt_extended import verify_jwt_in_request

from app.services.threshold_service import (
    list_thresholds,
    get_threshold,
    create_or_update_product_threshold,
    remove_threshold
)


threshold_bp = Blueprint(
    "thresholds",
    __name__,
    url_prefix="/api/thresholds"
)


@threshold_bp.get("")
def get_thresholds():
    verify_jwt_in_request()

    try:
        thresholds = list_thresholds()

        return jsonify([
            {
                "threshold_id": threshold.threshold_id,
                "product_id": threshold.product_id,
                "threshold_kg": float(threshold.threshold_kg),
                "product": (
                    {
                        "product_id": threshold.product.product_id,
                        "name": threshold.product.name
                    }
                    if threshold.product
                    else None
                )
            }
            for threshold in thresholds
        ]), 200

    except Exception as error:
        return jsonify({
            "message": str(error)
        }), 400


@threshold_bp.get("/<int:threshold_id>")
def get_one_threshold(threshold_id):
    verify_jwt_in_request()

    try:
        threshold = get_threshold(threshold_id)

        return jsonify({
            "threshold_id": threshold.threshold_id,
            "product_id": threshold.product_id,
            "threshold_kg": float(threshold.threshold_kg),
            "product": (
                {
                    "product_id": threshold.product.product_id,
                    "name": threshold.product.name
                }
                if threshold.product
                else None
            )
        }), 200

    except Exception as error:
        return jsonify({
            "message": str(error)
        }), 404


@threshold_bp.post("")
def save_threshold():
    verify_jwt_in_request()

    try:
        data = request.get_json() or {}

        product_id = data.get("product_id")
        threshold_kg = data.get("threshold_kg")

        if product_id is None:
            return jsonify({
                "message": "product_id is required."
            }), 400

        threshold = create_or_update_product_threshold(
            product_id,
            threshold_kg
        )

        return jsonify({
            "message": "Threshold saved successfully.",
            "threshold_id": threshold.threshold_id,
            "product_id": threshold.product_id,
            "threshold_kg": float(threshold.threshold_kg)
        }), 200

    except Exception as error:
        return jsonify({
            "message": str(error)
        }), 400


@threshold_bp.delete("/<int:threshold_id>")
def delete_threshold(threshold_id):
    verify_jwt_in_request()

    try:
        threshold = remove_threshold(threshold_id)

        return jsonify({
            "message": "Threshold deleted successfully.",
            "threshold_id": threshold.threshold_id
        }), 200

    except Exception as error:
        return jsonify({
            "message": str(error)
        }), 404