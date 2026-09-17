import requests

ACQUISITION_BASE_URL = "http://127.0.0.1:5100"


def configure_operation(operation_id, sections):
    response = requests.post(
        f"{ACQUISITION_BASE_URL}/internal/operations/configure",
        json={
            "operation_id": operation_id,
            "sections": sections
        },
        timeout=10
    )

    if not response.ok:
        raise RuntimeError(
            f"Acquisition configure error "
            f"{response.status_code}: {response.text}"
        )

    return response.json()


def start_weighing(operation_id, section_code=None):
    data = {}

    if section_code:
        data["section_code"] = section_code

    response = requests.post(
        f"{ACQUISITION_BASE_URL}"
        f"/internal/operations/"
        f"{operation_id}/weighing/start",
        json=data,
        timeout=10
    )

    if not response.ok:
        raise RuntimeError(
            f"Acquisition start error "
            f"{response.status_code}: {response.text}"
        )

    return response.json()


def get_weighing_status(operation_id, section_code=None):
    params = {}

    if section_code:
        params["section_code"] = section_code

    response = requests.get(
        f"{ACQUISITION_BASE_URL}"
        f"/internal/operations/"
        f"{operation_id}/weighing/status",
        params=params,
        timeout=5
    )

    if not response.ok:
        raise RuntimeError(
            f"Acquisition status error "
            f"{response.status_code}: {response.text}"
        )

    return response.json()


def validate_weighing(operation_id, section_code, user_id):
    response = requests.post(
        f"{ACQUISITION_BASE_URL}"
        f"/internal/operations/"
        f"{operation_id}/weighing/validate",
        json={
            "section_code": section_code,
            "user_id": user_id
        },
        timeout=5
    )

    if not response.ok:
        raise RuntimeError(
            f"Acquisition validation error "
            f"{response.status_code}: {response.text}"
        )

    return response.json()


def cancel_weighing(operation_id, section_code):
    response = requests.post(
        f"{ACQUISITION_BASE_URL}"
        f"/internal/operations/"
        f"{operation_id}/weighing/cancel",
        json={
            "section_code": section_code
        },
        timeout=5
    )

    if not response.ok:
        raise RuntimeError(
            f"Acquisition cancellation error "
            f"{response.status_code}: {response.text}"
        )

    return response.json()