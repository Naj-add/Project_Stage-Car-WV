from flask_jwt_extended import create_access_token
from werkzeug.security import check_password_hash

from app.repositories.user_repository import find_by_username


def authenticate(username, password):

    user = find_by_username(username)

    if user is None:
        return None

    if user.is_active != 1:
        return None

    if not check_password_hash(
        user.password_hash,
        password
    ):
        return None

    token = create_access_token(
        identity=str(user.user_id),
        additional_claims={
            "username": user.username,
            "role_id": user.role_id
        }
    )

    return {
        "access_token": token,

        "user": {
            "user_id": user.user_id,
            "username": user.username,
            "full_name": user.full_name,
            "email": user.email,
            "role_id": user.role_id
        }
    }