from flask import Blueprint, jsonify, request

from app.services.client_service import (
    get_all_clients,
    get_client,
    create_new_client,
    update_existing_client
)

from app.utils.authorization import admin_required


client_bp = Blueprint(
    "clients",
    __name__,
    url_prefix="/api/clients"
)


# =====================================================
# GET ALL CLIENTS
# =====================================================

@client_bp.get("")
@admin_required()
def get_clients():

    clients = get_all_clients()

    result = []

    for client in clients:

        result.append({
            "client_id": client.client_id,
            "name": client.name,
            "email": client.email,
            "phone": client.phone,
            "address": client.address
        })

    return jsonify(result), 200


# =====================================================
# GET ONE CLIENT
# =====================================================

@client_bp.get("/<int:client_id>")
@admin_required()
def get_one_client(client_id):

    client = get_client(client_id)

    if client is None:

        return jsonify({
            "message": "Client not found"
        }), 404

    return jsonify({
        "client_id": client.client_id,
        "name": client.name,
        "email": client.email,
        "phone": client.phone,
        "address": client.address
    }), 200


# =====================================================
# CREATE CLIENT
# =====================================================

@client_bp.post("")
@admin_required()
def create_client():

    data = request.get_json()

    if not data:

        return jsonify({
            "message": "Request body is required"
        }), 400

    name = data.get("name")
    email = data.get("email")
    phone = data.get("phone")
    address = data.get("address")

    if not name:

        return jsonify({
            "message": "Name is required"
        }), 400

    client, error = create_new_client(
        name=name,
        email=email,
        phone=phone,
        address=address
    )

    if error:

        return jsonify({
            "message": error
        }), 400

    return jsonify({
        "message": "Client created successfully",
        "client": {
            "client_id": client.client_id,
            "name": client.name,
            "email": client.email,
            "phone": client.phone,
            "address": client.address
        }
    }), 201


# =====================================================
# UPDATE CLIENT
# =====================================================

@client_bp.put("/<int:client_id>")
@admin_required()
def update_client(client_id):

    data = request.get_json()

    if not data:

        return jsonify({
            "message": "Request body is required"
        }), 400

    name = data.get("name")
    email = data.get("email")
    phone = data.get("phone")
    address = data.get("address")

    client, error = update_existing_client(
        client_id=client_id,
        name=name,
        email=email,
        phone=phone,
        address=address
    )

    if error:

        return jsonify({
            "message": error
        }), 400

    return jsonify({
        "message": "Client updated successfully",
        "client": {
            "client_id": client.client_id,
            "name": client.name,
            "email": client.email,
            "phone": client.phone,
            "address": client.address
        }
    }), 200


# =====================================================
# DELETE CLIENT
# =====================================================

@client_bp.delete("/<int:client_id>")
@admin_required()
def delete_client(client_id):

    client = get_client(client_id)

    if client is None:

        return jsonify({
            "message": "Client not found"
        }), 404

    from app.repositories.client_repository import delete_client as remove_client

    remove_client(client)

    return jsonify({
        "message": "Client deleted successfully"
    }), 200