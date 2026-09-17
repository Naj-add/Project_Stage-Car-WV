from app.db.database import db
from app.models.reconciliation import Reconciliation


def create_reconciliation(reconciliation):

    db.session.add(reconciliation)
    db.session.commit()

    return reconciliation


def find_by_operation(operation_id):

    return (
        Reconciliation.query
        .filter_by(operation_id=operation_id)
        .first()
    )


def get_reconciliation_by_operation(operation_id):

    return (
        Reconciliation.query
        .filter_by(operation_id=operation_id)
        .first()
    )