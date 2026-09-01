from app.db.database import db
from app.models.section_configuration import SectionConfiguration


def find_by_id(configuration_id):

    return SectionConfiguration.query.filter_by(
        configuration_id=configuration_id
    ).first()


def find_by_section_id(section_id):

    return SectionConfiguration.query.filter_by(
        section_id=section_id
    ).order_by(
        SectionConfiguration.configuration_id
    ).all()


def create_configuration(configuration):

    db.session.add(configuration)
    db.session.commit()

    return configuration


def update_configuration(configuration):

    db.session.commit()

    return configuration


def delete_configuration(configuration):

    db.session.delete(configuration)
    db.session.commit()