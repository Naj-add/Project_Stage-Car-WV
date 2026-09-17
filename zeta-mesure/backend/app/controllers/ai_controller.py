import os
import uuid
from pathlib import Path

from flask import Blueprint, jsonify, request
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity

from app.services.ai_service import AIService
from app.services.event_service import record_event


ai_bp = Blueprint(
    "ai",
    __name__,
    url_prefix="/api/ai"
)

ai_service = AIService()


# ============================================================
# TEMPORARY UPLOAD DIRECTORY
# ============================================================

UPLOAD_DIR = (
    Path(__file__).resolve().parent.parent.parent
    / "uploads"
    / "ai"
)

UPLOAD_DIR.mkdir(
    parents=True,
    exist_ok=True
)


def save_uploaded_file(file):

    if file is None:
        return None

    original_name = file.filename or "image.jpg"

    extension = Path(
        original_name
    ).suffix.lower()

    if extension not in [
        ".jpg",
        ".jpeg",
        ".png",
        ".webp"
    ]:
        extension = ".jpg"

    filename = (
        f"{uuid.uuid4().hex}"
        f"{extension}"
    )

    path = UPLOAD_DIR / filename

    file.save(path)

    return path


# ============================================================
# HEALTH CHECK
# ============================================================

@ai_bp.get("/health")
def ai_health():

    return jsonify({
        "status": "ok",
        "service": "AI"
    }), 200


# ============================================================
# MERCHANDISE ANALYSIS
# ============================================================

@ai_bp.post(
    "/operations/<int:operation_id>/merchandise"
)
def analyze_merchandise(operation_id):

    verify_jwt_in_request()

    user_id = int(
        get_jwt_identity()
    )

    image = request.files.get(
        "image"
    )

    section_code = request.form.get(
        "section_code"
    )

    if image is None:

        return jsonify({
            "message": "image is required"
        }), 400

    image_path = save_uploaded_file(
        image
    )

    try:

        result, error = (
            ai_service.analyze_merchandise(
                operation_id=operation_id,
                image_path=str(image_path),
                section_code=section_code
            )
        )

        if error:

            return jsonify({
                "message": error
            }), 400

        # Record AI event.
        event_type = result["status"]

        record_event(
            operation_id=operation_id,
            event_type=event_type,
            user_id=user_id
        )

        return jsonify(result), 200

    except Exception as error:

        return jsonify({
            "message": str(error)
        }), 500

    finally:

        if image_path and image_path.exists():
            try:
                os.remove(image_path)
            except Exception:
                pass


# ============================================================
# PLATE ENTRANCE ANALYSIS
# ============================================================

@ai_bp.post(
    "/operations/<int:operation_id>/plate/entrance"
)
def analyze_plate_entrance(operation_id):

    verify_jwt_in_request()

    user_id = int(
        get_jwt_identity()
    )

    image = request.files.get(
        "image"
    )

    if image is None:

        return jsonify({
            "message": "image is required"
        }), 400

    image_path = save_uploaded_file(
        image
    )

    try:

        result = ai_service.analyze_plate(
            str(image_path)
        )

        event_type = result.get(
            "status",
            "PLATE_ANALYZED"
        )

        record_event(
            operation_id=operation_id,
            event_type=event_type,
            user_id=user_id
        )

        return jsonify(
            result
        ), 200

    except Exception as error:

        return jsonify({
            "message": str(error)
        }), 500

    finally:

        if image_path and image_path.exists():
            try:
                os.remove(image_path)
            except Exception:
                pass


# ============================================================
# PLATE EXIT ANALYSIS
# ============================================================

@ai_bp.post(
    "/operations/<int:operation_id>/plate/exit"
)
def analyze_plate_exit(operation_id):

    verify_jwt_in_request()

    user_id = int(
        get_jwt_identity()
    )

    image = request.files.get(
        "image"
    )

    if image is None:

        return jsonify({
            "message": "image is required"
        }), 400

    image_path = save_uploaded_file(
        image
    )

    try:

        result = ai_service.analyze_plate(
            str(image_path)
        )

        event_type = result.get(
            "status",
            "PLATE_ANALYZED"
        )

        record_event(
            operation_id=operation_id,
            event_type=event_type,
            user_id=user_id
        )

        return jsonify(
            result
        ), 200

    except Exception as error:

        return jsonify({
            "message": str(error)
        }), 500

    finally:

        if image_path and image_path.exists():
            try:
                os.remove(image_path)
            except Exception:
                pass


# ============================================================
# VERIFY ENTRANCE VS EXIT
# ============================================================

@ai_bp.post(
    "/operations/<int:operation_id>/plate/verify"
)
def verify_plate(operation_id):

    verify_jwt_in_request()

    user_id = int(
        get_jwt_identity()
    )

    entrance_image = request.files.get(
        "entrance_image"
    )

    exit_image = request.files.get(
        "exit_image"
    )

    if entrance_image is None:

        return jsonify({
            "message": "entrance_image is required"
        }), 400

    if exit_image is None:

        return jsonify({
            "message": "exit_image is required"
        }), 400

    entrance_path = save_uploaded_file(
        entrance_image
    )

    exit_path = save_uploaded_file(
        exit_image
    )

    try:

        result = ai_service.verify_plates(
            entrance_image=str(
                entrance_path
            ),
            exit_image=str(
                exit_path
            )
        )

        # Record the final verification event.
        record_event(
            operation_id=operation_id,
            event_type=result["status"],
            user_id=user_id
        )

        return jsonify(
            result
        ), 200

    except Exception as error:

        return jsonify({
            "message": str(error)
        }), 500

    finally:

        for path in [
            entrance_path,
            exit_path
        ]:

            if path and path.exists():

                try:
                    os.remove(path)
                except Exception:
                    pass