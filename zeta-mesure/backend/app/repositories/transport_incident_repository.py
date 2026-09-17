from app.db.database import db
from app.models.transport_incident import TransportIncident


def create_incident(incident):
    db.session.add(incident)
    db.session.commit()
    db.session.refresh(incident)
    return incident


def find_incident(incident_id):
    return TransportIncident.query.filter_by(
        incident_id=incident_id
    ).first()


def find_incidents():
    return TransportIncident.query.order_by(
        TransportIncident.incident_id.desc()
    ).all()


def update_incident(incident):
    db.session.commit()
    db.session.refresh(incident)
    return incident