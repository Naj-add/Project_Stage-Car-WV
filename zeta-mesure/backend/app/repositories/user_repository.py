from app.db.database import db
from app.models.user import User


def find_by_username(username):

    return User.query.filter_by(
        username=username
    ).first()


def find_by_id(user_id):

    return User.query.filter_by(
        user_id=user_id
    ).first()


def find_all_users():

    return User.query.order_by(
        User.user_id
    ).all()


def create_user(user):

    db.session.add(user)
    db.session.commit()

    return user


def update_user(user):

    db.session.commit()

    return user


def delete_user(user):

    db.session.delete(user)
    db.session.commit()