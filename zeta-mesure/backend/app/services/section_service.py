from app.models.section import Section
from app.models.section_product import SectionProduct

from app.repositories.section_repository import (
    find_all_sections,
    find_by_id,
    find_by_code,
    create_section,
    update_section,
    delete_section,
)

from app.db.database import db


def get_all_sections():

    return find_all_sections()


def get_section(section_id):

    return find_by_id(section_id)


def create_new_section(
    code,
    name,
    description=None
):

    existing_section = find_by_code(code)

    if existing_section is not None:
        return None, "Section code already exists"

    section = Section(
        code=code,
        name=name,
        description=description,
        is_active=1
    )

    create_section(section)

    return section, None


def update_existing_section(
    section_id,
    code=None,
    name=None,
    description=None,
    is_active=None
):

    section = find_by_id(section_id)

    if section is None:
        return None, "Section not found"

    if code is not None:

        existing_section = find_by_code(code)

        if (
            existing_section is not None
            and existing_section.section_id != section_id
        ):
            return None, "Section code already exists"

        section.code = code

    if name is not None:
        section.name = name

    if description is not None:
        section.description = description

    if is_active is not None:

        if is_active not in [0, 1]:
            return None, "is_active must be 0 or 1"

        section.is_active = is_active

    update_section(section)

    return section, None


def remove_section(section):

    delete_section(section)


def add_product_to_section(
    section_id,
    product_id
):

    section = find_by_id(section_id)

    if section is None:
        return None, "Section not found"

    existing = SectionProduct.query.filter_by(
        section_id=section_id,
        product_id=product_id
    ).first()

    if existing is not None:
        return None, "Product already assigned to this section"

    section_product = SectionProduct(
        section_id=section_id,
        product_id=product_id
    )

    db.session.add(section_product)
    db.session.commit()

    return section_product, None


def remove_product_from_section(
    section_id,
    product_id
):

    section_product = SectionProduct.query.filter_by(
        section_id=section_id,
        product_id=product_id
    ).first()

    if section_product is None:
        return None, "Product is not assigned to this section"

    db.session.delete(section_product)
    db.session.commit()

    return section_product, None