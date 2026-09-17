from app.db.database import db
from app.models.dispatch import Dispatch


def find_all_dispatches():

    return (
        Dispatch.query
        .order_by(Dispatch.dispatch_id.desc())
        .all()
    )


def find_dispatch_by_id(dispatch_id):

    return Dispatch.query.filter_by(
        dispatch_id=dispatch_id
    ).first()


def create_dispatch(dispatch):

    db.session.add(dispatch)

    db.session.commit()

    return dispatch