from app.models.client import Client

from app.repositories.client_repository import (
    find_all_clients,
    find_by_id,
    create_client,
    update_client,
)


def get_all_clients():

    return find_all_clients()


def get_client(client_id):

    return find_by_id(client_id)


def create_new_client(
    name,
    email=None,
    phone=None,
    address=None
):

    client = Client(
        name=name,
        email=email,
        phone=phone,
        address=address
    )

    create_client(client)

    return client, None


def update_existing_client(
    client_id,
    name=None,
    email=None,
    phone=None,
    address=None
):

    client = find_by_id(client_id)

    if client is None:
        return None, "Client not found"

    if name is not None:
        client.name = name

    if email is not None:
        client.email = email

    if phone is not None:
        client.phone = phone

    if address is not None:
        client.address = address

    update_client(client)

    return client, None