from app.db.database import db
from app.models.threshold import Threshold


def get_all_thresholds():
    return (
        Threshold.query
        .order_by(Threshold.threshold_id)
        .all()
    )


def get_threshold_by_product(product_id):
    return (
        Threshold.query
        .filter_by(product_id=product_id)
        .first()
    )


def get_threshold_by_id(threshold_id):
    return (
        Threshold.query
        .filter_by(threshold_id=threshold_id)
        .first()
    )


def create_threshold(threshold):
    db.session.add(threshold)
    db.session.commit()
    return threshold


def update_threshold(threshold, threshold_kg):
    threshold.threshold_kg = threshold_kg
    db.session.commit()
    return threshold


def delete_threshold(threshold):
    db.session.delete(threshold)
    db.session.commit()