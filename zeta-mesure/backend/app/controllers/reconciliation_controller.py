from flask import Blueprint, jsonify
from flask_jwt_extended import verify_jwt_in_request

from app.services.reconciliation_service import (
    reconcile_operation,
    get_operation_reconciliation
)

from app.models.reconciliation import Reconciliation


reconciliation_bp = Blueprint(
    "reconciliations",
    __name__,
    url_prefix="/api/reconciliations"
)


# ============================================================
# GET ALL RECONCILIATIONS
# ============================================================

@reconciliation_bp.get("")
def get_all_reconciliations():

    verify_jwt_in_request()

    try:

        reconciliations = (
            Reconciliation.query
            .order_by(
                Reconciliation.reconciliation_id.desc()
            )
            .all()
        )

        return jsonify([
            {
                "reconciliation_id":
                    reconciliation.reconciliation_id,

                "operation_id":
                    reconciliation.operation_id,

                "expected_weight":
                    float(reconciliation.expected_weight),

                "weighed_weight":
                    float(reconciliation.weighed_weight),

                "difference":
                    float(reconciliation.difference),

                "applied_threshold":
                    float(reconciliation.applied_threshold),

                "status":
                    reconciliation.status
            }

            for reconciliation in reconciliations

        ]), 200

    except Exception as error:

        return jsonify({
            "message": str(error)
        }), 500


# ============================================================
# GET ONE RECONCILIATION
# ============================================================

@reconciliation_bp.get("/operation/<int:operation_id>")
def get_reconciliation(operation_id):

    verify_jwt_in_request()

    try:

        reconciliation = get_operation_reconciliation(
            operation_id
        )

        if reconciliation is None:

            return jsonify({
                "message":
                    "Reconciliation not found."
            }), 404

        return jsonify({

            "reconciliation_id":
                reconciliation.reconciliation_id,

            "operation_id":
                reconciliation.operation_id,

            "expected_weight":
                float(
                    reconciliation.expected_weight
                ),

            "weighed_weight":
                float(
                    reconciliation.weighed_weight
                ),

            "difference":
                float(
                    reconciliation.difference
                ),

            "applied_threshold":
                float(
                    reconciliation.applied_threshold
                ),

            "status":
                reconciliation.status

        }), 200

    except Exception as error:

        return jsonify({
            "message": str(error)
        }), 500


# ============================================================
# RECONCILE OPERATION
# ============================================================

@reconciliation_bp.post("/operation/<int:operation_id>")
def reconcile(operation_id):

    verify_jwt_in_request()

    try:

        reconciliation = reconcile_operation(
            operation_id
        )

        return jsonify({

            "message":
                "Reconciliation completed",

            "reconciliation_id":
                reconciliation.reconciliation_id,

            "operation_id":
                reconciliation.operation_id,

            "expected_weight":
                float(
                    reconciliation.expected_weight
                ),

            "weighed_weight":
                float(
                    reconciliation.weighed_weight
                ),

            "difference":
                float(
                    reconciliation.difference
                ),

            "applied_threshold":
                float(
                    reconciliation.applied_threshold
                ),

            "status":
                reconciliation.status

        }), 200

    except Exception as error:

        return jsonify({
            "message": str(error)
        }), 400