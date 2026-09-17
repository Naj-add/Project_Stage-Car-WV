from flask import Blueprint, jsonify, request
from flask_jwt_extended import verify_jwt_in_request

from app.services.weighing_service import (
    get_operation_weighings,
    save_validated_weighing
)


weighing_bp = Blueprint(
    "weighings",
    __name__,
    url_prefix="/api/weighings"
)


# ============================================================
# GET WEIGHINGS FOR AN OPERATION
# ============================================================

@weighing_bp.get("/operation/<int:operation_id>")
def get_weighings(operation_id):

    verify_jwt_in_request()

    weighings = get_operation_weighings(
        operation_id
    )

    result = []

    for weighing in weighings:

        result.append({
            "weighing_id": weighing.weighing_id,
            "operation_id": weighing.operation_id,
            "section_id": weighing.section_id,
            "weight": float(weighing.weight),
            "weighed_at":
                weighing.weighed_at.isoformat()
                if weighing.weighed_at else None,
            "source_s7": weighing.source_s7,
            "is_valid": weighing.is_valid
        })

    return jsonify(result), 200


# ============================================================
# CREATE / SAVE A WEIGHING
# ============================================================

@weighing_bp.post("")
def create_weighing_route():

    verify_jwt_in_request()

    data = request.get_json(silent=True) or {}

    required = [
        "operation_id",
        "section_id",
        "weight"
    ]

    for field in required:

        if data.get(field) is None:
            return jsonify({
                "message": f"{field} is required"
            }), 400

    try:

        weighing = save_validated_weighing(
            operation_id=int(
                data["operation_id"]
            ),
            section_id=int(
                data["section_id"]
            ),
            weight=float(
                data["weight"]
            ),
            source_s7=data.get(
                "source_s7",
                "MANUAL"
            )
        )

        return jsonify({
            "message": "Weighing recorded successfully",
            "weighing_id": weighing.weighing_id,
            "operation_id": weighing.operation_id,
            "section_id": weighing.section_id,
            "weight": float(weighing.weight),
            "weighed_at":
                weighing.weighed_at.isoformat()
                if weighing.weighed_at else None,
            "source_s7": weighing.source_s7,
            "is_valid": weighing.is_valid
        }), 201

    except Exception as error:

        return jsonify({
            "message": str(error)
        }), 400