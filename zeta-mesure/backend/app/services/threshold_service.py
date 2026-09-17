from app.models.threshold import Threshold

from app.repositories.threshold_repository import (
    get_all_thresholds,
    get_threshold_by_product,
    get_threshold_by_id,
    create_threshold,
    update_threshold,
    delete_threshold
)


def list_thresholds():
    return get_all_thresholds()


def get_threshold(threshold_id):
    threshold = get_threshold_by_id(threshold_id)

    if threshold is None:
        raise ValueError("Threshold not found.")

    return threshold


def create_or_update_product_threshold(product_id, threshold_kg):

    if threshold_kg is None:
        raise ValueError("Threshold is required.")

    try:
        threshold_kg = float(threshold_kg)
    except (TypeError, ValueError):
        raise ValueError("Threshold must be a number.")

    if threshold_kg < 0:
        raise ValueError("Threshold cannot be negative.")

    existing = get_threshold_by_product(product_id)

    if existing:
        return update_threshold(
            existing,
            threshold_kg
        )

    threshold = Threshold(
        product_id=product_id,
        threshold_kg=threshold_kg
    )

    return create_threshold(threshold)


def remove_threshold(threshold_id):

    threshold = get_threshold(threshold_id)

    delete_threshold(threshold)

    return threshold