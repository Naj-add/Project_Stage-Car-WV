from datetime import datetime

from app.models.dispatch import Dispatch

from app.repositories.dispatch_repository import (
    find_all_dispatches,
    find_dispatch_by_id,
    create_dispatch
)


def get_all_dispatches():

    return find_all_dispatches()


def get_dispatch(dispatch_id):

    return find_dispatch_by_id(
        dispatch_id
    )


def create_new_dispatch(
    command_id,
    user_id
):

    dispatch = Dispatch(

        command_id=command_id,

        user_id=user_id,

        assigned_at=datetime.now()

    )

    create_dispatch(dispatch)

    return dispatch