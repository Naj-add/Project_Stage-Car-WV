from werkzeug.security import generate_password_hash

from app.db.database import db
from app.models.user import User
from app.repositories.user_repository import (
    find_all_users,
    find_by_id,
    find_by_username,
    create_user,
    update_user
)
from app.repositories.role_repository import find_by_id as find_role_by_id


def get_all_users():

    return find_all_users()


def get_user(user_id):

    return find_by_id(user_id)


def create_new_user(
    username,
    password,
    full_name,
    email,
    role_id
):

    existing_user = find_by_username(username)

    if existing_user:
        return None, "Username already exists"

    role = find_role_by_id(role_id)

    if role is None:
        return None, "Role not found"

    user = User(
        username=username,
        password_hash=generate_password_hash(
            password,
            method="scrypt"
        ),
        full_name=full_name,
        email=email,
        role_id=role_id,
        is_active=1
    )

    create_user(user)

    return user, None


def update_existing_user(
    user_id,
    full_name=None,
    email=None,
    role_id=None,
    is_active=None
):

    user = find_by_id(user_id)

    if user is None:
        return None, "User not found"

    if role_id is not None:

        role = find_role_by_id(role_id)

        if role is None:
            return None, "Role not found"

        user.role_id = role_id

    if full_name is not None:
        user.full_name = full_name

    if email is not None:
        user.email = email

    if is_active is not None:
        user.is_active = is_active

    update_user(user)

    return user, None