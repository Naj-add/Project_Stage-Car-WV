from flask import Blueprint, jsonify, request

from app.services.section_service import (
    get_all_sections,
    get_section,
    create_new_section,
    update_existing_section,
    remove_section,
    add_product_to_section,
    remove_product_from_section,
)

from app.services.section_configuration_service import (
    get_section_configurations,
    create_new_configuration,
    update_existing_configuration,
    get_configuration,
    remove_configuration,
)

from app.services.product_service import get_product

from app.utils.authorization import admin_required


section_bp = Blueprint(
    "sections",
    __name__,
    url_prefix="/api/sections"
)


# =====================================================
# GET ALL SECTIONS
# =====================================================

@section_bp.get("")
@admin_required()
def get_sections():

    sections = get_all_sections()

    result = []

    for section in sections:

        result.append({
            "section_id": section.section_id,
            "code": section.code,
            "name": section.name,
            "description": section.description,
            "is_active": section.is_active
        })

    return jsonify(result), 200


# =====================================================
# GET ONE SECTION
# =====================================================

@section_bp.get("/<int:section_id>")
@admin_required()
def get_one_section(section_id):

    section = get_section(section_id)

    if section is None:

        return jsonify({
            "message": "Section not found"
        }), 404

    return jsonify({
        "section_id": section.section_id,
        "code": section.code,
        "name": section.name,
        "description": section.description,
        "is_active": section.is_active
    }), 200


# =====================================================
# CREATE SECTION
# =====================================================

@section_bp.post("")
@admin_required()
def create_section():

    data = request.get_json()

    if not data:

        return jsonify({
            "message": "Request body is required"
        }), 400

    code = data.get("code")
    name = data.get("name")
    description = data.get("description")

    if not code:

        return jsonify({
            "message": "Section code is required"
        }), 400

    if not name:

        return jsonify({
            "message": "Section name is required"
        }), 400

    section, error = create_new_section(
        code=code,
        name=name,
        description=description
    )

    if error:

        return jsonify({
            "message": error
        }), 400

    return jsonify({
        "message": "Section created successfully",
        "section": {
            "section_id": section.section_id,
            "code": section.code,
            "name": section.name,
            "description": section.description,
            "is_active": section.is_active
        }
    }), 201


# =====================================================
# UPDATE SECTION
# =====================================================

@section_bp.put("/<int:section_id>")
@admin_required()
def update_section(section_id):

    data = request.get_json()

    if not data:

        return jsonify({
            "message": "Request body is required"
        }), 400

    section, error = update_existing_section(
        section_id=section_id,
        code=data.get("code"),
        name=data.get("name"),
        description=data.get("description"),
        is_active=data.get("is_active")
    )

    if error:

        status_code = (
            404
            if error == "Section not found"
            else 400
        )

        return jsonify({
            "message": error
        }), status_code

    return jsonify({
        "message": "Section updated successfully",
        "section": {
            "section_id": section.section_id,
            "code": section.code,
            "name": section.name,
            "description": section.description,
            "is_active": section.is_active
        }
    }), 200


# =====================================================
# DELETE SECTION
# =====================================================

@section_bp.delete("/<int:section_id>")
@admin_required()
def delete_section(section_id):

    section = get_section(section_id)

    if section is None:

        return jsonify({
            "message": "Section not found"
        }), 404

    remove_section(section)

    return jsonify({
        "message": "Section deleted successfully"
    }), 200


# =====================================================
# ADD PRODUCT TO SECTION
# =====================================================

@section_bp.post("/<int:section_id>/products/<int:product_id>")
@admin_required()
def assign_product(section_id, product_id):

    product = get_product(product_id)

    if product is None:

        return jsonify({
            "message": "Product not found"
        }), 404

    assignment, error = add_product_to_section(
        section_id=section_id,
        product_id=product_id
    )

    if error:

        status_code = (
            404
            if error == "Section not found"
            else 400
        )

        return jsonify({
            "message": error
        }), status_code

    return jsonify({
        "message": "Product assigned to section successfully",
        "section_product_id":
            assignment.section_product_id
    }), 201


# =====================================================
# REMOVE PRODUCT FROM SECTION
# =====================================================

@section_bp.delete(
    "/<int:section_id>/products/<int:product_id>"
)
@admin_required()
def unassign_product(section_id, product_id):

    assignment, error = remove_product_from_section(
        section_id=section_id,
        product_id=product_id
    )

    if error:

        return jsonify({
            "message": error
        }), 404

    return jsonify({
        "message": "Product removed from section successfully"
    }), 200


# =====================================================
# GET SECTION CONFIGURATIONS
# =====================================================

@section_bp.get("/<int:section_id>/configurations")
@admin_required()
def get_configurations(section_id):

    section = get_section(section_id)

    if section is None:

        return jsonify({
            "message": "Section not found"
        }), 404

    configurations = get_section_configurations(
        section_id
    )

    result = []

    for configuration in configurations:

        result.append({
            "configuration_id":
                configuration.configuration_id,
            "section_id":
                configuration.section_id,
            "configuration_type":
                configuration.configuration_type,
            "configuration_name":
                configuration.configuration_name,
            "quantity":
                float(configuration.quantity),
            "is_required":
                configuration.is_required,
            "details":
                configuration.details
        })

    return jsonify(result), 200


# =====================================================
# CREATE CONFIGURATION
# =====================================================

@section_bp.post(
    "/<int:section_id>/configurations"
)
@admin_required()
def create_configuration(section_id):

    section = get_section(section_id)

    if section is None:

        return jsonify({
            "message": "Section not found"
        }), 404

    data = request.get_json()

    if not data:

        return jsonify({
            "message": "Request body is required"
        }), 400

    configuration_type = data.get(
        "configuration_type"
    )

    configuration_name = data.get(
        "configuration_name"
    )

    quantity = data.get(
        "quantity",
        1
    )

    is_required = data.get(
        "is_required",
        1
    )

    details = data.get(
        "details"
    )

    if not configuration_type:

        return jsonify({
            "message":
                "Configuration type is required"
        }), 400

    if not configuration_name:

        return jsonify({
            "message":
                "Configuration name is required"
        }), 400

    configuration, error = create_new_configuration(
        section_id=section_id,
        configuration_type=configuration_type,
        configuration_name=configuration_name,
        quantity=quantity,
        is_required=is_required,
        details=details
    )

    if error:

        return jsonify({
            "message": error
        }), 400

    return jsonify({
        "message":
            "Configuration created successfully",
        "configuration": {
            "configuration_id":
                configuration.configuration_id,
            "section_id":
                configuration.section_id,
            "configuration_type":
                configuration.configuration_type,
            "configuration_name":
                configuration.configuration_name,
            "quantity":
                float(configuration.quantity),
            "is_required":
                configuration.is_required,
            "details":
                configuration.details
        }
    }), 201


# =====================================================
# UPDATE CONFIGURATION
# =====================================================

@section_bp.put(
    "/configurations/<int:configuration_id>"
)
@admin_required()
def update_configuration(configuration_id):

    data = request.get_json()

    if not data:

        return jsonify({
            "message": "Request body is required"
        }), 400

    configuration, error = update_existing_configuration(
        configuration_id=configuration_id,
        configuration_type=data.get(
            "configuration_type"
        ),
        configuration_name=data.get(
            "configuration_name"
        ),
        quantity=data.get(
            "quantity"
        ),
        is_required=data.get(
            "is_required"
        ),
        details=data.get(
            "details"
        )
    )

    if error:

        status_code = (
            404
            if error == "Configuration not found"
            else 400
        )

        return jsonify({
            "message": error
        }), status_code

    return jsonify({
        "message":
            "Configuration updated successfully"
    }), 200


# =====================================================
# DELETE CONFIGURATION
# =====================================================

@section_bp.delete(
    "/configurations/<int:configuration_id>"
)
@admin_required()
def delete_configuration(configuration_id):

    configuration = get_configuration(
        configuration_id
    )

    if configuration is None:

        return jsonify({
            "message": "Configuration not found"
        }), 404

    remove_configuration(configuration)

    return jsonify({
        "message":
            "Configuration deleted successfully"
    }), 200


# =====================================================
# GET PRODUCTS OF A SECTION
# =====================================================

@section_bp.get("/<int:section_id>/products")
@admin_required()
def get_section_products(section_id):

    section = get_section(section_id)

    if section is None:
        return jsonify({
            "message": "Section not found"
        }), 404

    products = []

    for section_product in section.section_products:

        product = section_product.product

        products.append({
            "product_id": product.product_id,
            "code": product.code,
            "name": product.name,
            "description": product.description,
            "unit": product.unit
        })

    return jsonify(products), 200