from app.db.database import db
from app.models.client import Client


def find_all_clients():

    return Client.query.order_by(
        Client.client_id
    ).all()


def find_by_id(client_id):

    return Client.query.filter_by(
        client_id=client_id
    ).first()


def create_client(client):

    db.session.add(client)
    db.session.commit()

    return client


def update_client(client):

    db.session.commit()

    return client


def delete_client(client):

    db.session.delete(client)
    db.session.commit()