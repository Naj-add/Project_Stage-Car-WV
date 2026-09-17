from app.db.database import db

from app.models.weighing import Weighing


def create_weighing(weighing):

    db.session.add(weighing)

    db.session.commit()

    return weighing


def find_weighings_by_operation(
    operation_id
):

    return (
        Weighing.query
        .filter_by(
            operation_id=operation_id
        )
        .order_by(
            Weighing.weighed_at.asc()
        )
        .all()
    )