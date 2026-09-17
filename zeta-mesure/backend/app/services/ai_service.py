from ai.merchandise.service import analyze_merchandise
from ai.plate.service import PlateService
from ai.plate.matcher import compare_plates

from app.models.operation import Operation
from app.models.command_line import CommandLine
from app.models.product import Product


class AIService:

    def __init__(self):
        self.plate_service = PlateService()

    # =========================================================
    # GET EXPECTED PRODUCT FROM OPERATION
    # =========================================================

    def get_expected_product(
        self,
        operation_id,
        section_code=None
    ):

        operation = Operation.query.filter_by(
            operation_id=operation_id
        ).first()

        if operation is None:
            return None, "Operation not found"

        command_lines = CommandLine.query.filter_by(
            command_id=operation.command_id
        ).order_by(
            CommandLine.command_line_id
        ).all()

        if not command_lines:
            return None, "No command lines found for operation"

        selected_line = None

        # -----------------------------------------------------
        # Try to select the product associated with the section
        # -----------------------------------------------------

        if section_code:

            from app.models.section import Section
            from app.models.section_product import SectionProduct

            section = Section.query.filter_by(
                code=section_code
            ).first()

            if section:

                section_product = SectionProduct.query.filter_by(
                    section_id=section.section_id
                ).first()

                if section_product:

                    for line in command_lines:

                        if (
                            line.product_id
                            == section_product.product_id
                        ):
                            selected_line = line
                            break

        # -----------------------------------------------------
        # Fallback to first command line
        # -----------------------------------------------------

        if selected_line is None:
            selected_line = command_lines[0]

        product = Product.query.filter_by(
            product_id=selected_line.product_id
        ).first()

        if product is None:
            return None, "Expected product not found"

        return {
            "product_id": product.product_id,
            "product_code": product.code,
            "product_name": product.name,
            "expected_weight": float(
                selected_line.expected_weight
            )
        }, None

    # =========================================================
    # MERCHANDISE ANALYSIS
    # =========================================================

    def analyze_merchandise(
        self,
        operation_id,
        image_path,
        section_code=None
    ):

        expected, error = self.get_expected_product(
            operation_id,
            section_code
        )

        if error:
            return None, error

        # -----------------------------------------------------
        # YOUR EXISTING AI FUNCTION
        # -----------------------------------------------------

        result = analyze_merchandise(
            image_path=image_path,
            expected_product=expected["product_name"]
        )

        detected_product = result.get(
            "detected_product"
        )

        confidence = float(
            result.get("confidence", 0.0)
        )

        match = bool(
            result.get("match", False)
        )

        reason = result.get(
            "reason"
        )

        if detected_product is None:

            return {
                "success": False,
                "status": "MERCHANDISE_NOT_DETECTED",
                "operation_id": operation_id,
                "expected_product":
                    expected["product_name"],
                "detected_product": None,
                "confidence": confidence,
                "match": False,
                "reason": reason,
                "alert_required": True
            }, None

        status = (
            "MERCHANDISE_MATCH"
            if match
            else "MERCHANDISE_MISMATCH"
        )

        return {
            "success": True,
            "status": status,
            "operation_id": operation_id,
            "expected_product":
                result["expected_product"],
            "detected_product":
                detected_product,
            "confidence":
                confidence,
            "match":
                match,
            "reason":
                reason,
            "alert_required":
                not match
        }, None

    # =========================================================
    # PLATE ANALYSIS
    # =========================================================

    def analyze_plate(
        self,
        image_path
    ):

        return self.plate_service.analyze(
            image_path
        )

    # =========================================================
    # PLATE VERIFICATION
    # =========================================================

    def verify_plates(
        self,
        entrance_image,
        exit_image
    ):

        entrance_result = (
            self.plate_service.analyze(
                entrance_image
            )
        )

        if not entrance_result.get("success"):

            return {
                "success": False,
                "status":
                    "ENTRANCE_PLATE_NOT_DETECTED",
                "entrance":
                    entrance_result,
                "exit": None,
                "match": False,
                "alert_required": True
            }

        exit_result = (
            self.plate_service.analyze(
                exit_image
            )
        )

        if not exit_result.get("success"):

            return {
                "success": False,
                "status":
                    "EXIT_PLATE_NOT_DETECTED",
                "entrance":
                    entrance_result,
                "exit":
                    exit_result,
                "match": False,
                "alert_required": True
            }

        comparison = compare_plates(
            entrance_result.get("plate"),
            exit_result.get("plate")
        )

        return {
            "success": True,
            "status":
                comparison["status"],
            "entrance":
                entrance_result,
            "exit":
                exit_result,
            "match":
                comparison["match"],
            "alert_required":
                not comparison["match"]
        }