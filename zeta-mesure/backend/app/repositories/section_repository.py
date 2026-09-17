from app.db.database import db
from app.models.section import Section


def find_all_sections():

    return Section.query.order_by(
        Section.section_id
    ).all()


def find_by_id(section_id):

    return Section.query.filter_by(
        section_id=section_id
    ).first()


def find_by_code(code):

    return Section.query.filter_by(
        code=code
    ).first()


def create_section(section):

    db.session.add(section)
    db.session.commit()

    return section


def update_section(section):

    db.session.commit()

    return section


def delete_section(section):

    db.session.delete(section)
    db.session.commit()