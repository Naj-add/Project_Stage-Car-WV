from app.models.role import Role


def find_all_roles():
    return Role.query.order_by(Role.role_id).all()


def find_by_id(role_id):
    return Role.query.filter_by(
        role_id=role_id
    ).first()