from app.db.database import db
from app.models.operation import Operation


def find_all_operations():
    return Operation.query.order_by(
        Operation.operation_id.desc()
    ).all()


def find_operation_by_id(operation_id):
    return Operation.query.filter_by(
        operation_id=operation_id
    ).first()


def create_operation(operation):
    db.session.add(operation)
    db.session.commit()

    return operation


def update_operation(operation):
    db.session.commit()

    return operation