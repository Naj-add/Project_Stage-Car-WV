from app.models.section_configuration import SectionConfiguration

from app.repositories.section_configuration_repository import (
    find_by_id,
    find_by_section_id,
    create_configuration,
    update_configuration,
    delete_configuration,
)


def get_section_configurations(section_id):

    return find_by_section_id(section_id)


def get_configuration(configuration_id):

    return find_by_id(configuration_id)


def create_new_configuration(
    section_id,
    configuration_type,
    configuration_name,
    quantity=1,
    is_required=1,
    details=None
):

    if quantity <= 0:
        return None, "Quantity must be greater than 0"

    if is_required not in [0, 1]:
        return None, "is_required must be 0 or 1"

    configuration = SectionConfiguration(
        section_id=section_id,
        configuration_type=configuration_type,
        configuration_name=configuration_name,
        quantity=quantity,
        is_required=is_required,
        details=details
    )

    create_configuration(configuration)

    return configuration, None


def update_existing_configuration(
    configuration_id,
    configuration_type=None,
    configuration_name=None,
    quantity=None,
    is_required=None,
    details=None
):

    configuration = find_by_id(configuration_id)

    if configuration is None:
        return None, "Configuration not found"

    if configuration_type is not None:
        configuration.configuration_type = configuration_type

    if configuration_name is not None:
        configuration.configuration_name = configuration_name

    if quantity is not None:

        if quantity <= 0:
            return None, "Quantity must be greater than 0"

        configuration.quantity = quantity

    if is_required is not None:

        if is_required not in [0, 1]:
            return None, "is_required must be 0 or 1"

        configuration.is_required = is_required

    if details is not None:
        configuration.details = details

    update_configuration(configuration)

    return configuration, None


def remove_configuration(configuration):

    delete_configuration(configuration)