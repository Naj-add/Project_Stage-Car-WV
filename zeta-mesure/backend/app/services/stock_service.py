from datetime import datetime

from app.db.database import db

from app.models.stock import Stock
from app.models.stock_movement import StockMovement
from app.models.section import Section
from app.models.product import Product

from app.repositories.stock_repository import (
    find_all_stocks,
    find_stock,
    create_stock,
    find_all_movements,
    find_movements_by_stock,
    create_movement
)


def get_all_stocks():

    return find_all_stocks()


def get_stock(
    section_id,
    product_id
):

    return find_stock(
        section_id,
        product_id
    )


def get_all_stock_movements():

    return find_all_movements()


def get_stock_movements(stock_id):

    return find_movements_by_stock(stock_id)


def apply_stock_movement(
    section_id,
    product_id,
    movement_type,
    quantity,
    reason,
    user_id
):

    # --------------------------------------------------
    # Validation
    # --------------------------------------------------

    if quantity <= 0:
        raise ValueError(
            "Quantity must be greater than zero."
        )

    if movement_type not in [
        "ALIMENTATION",
        "LIQUIDATION"
    ]:
        raise ValueError(
            "Invalid movement type."
        )

    # --------------------------------------------------
    # Check section
    # --------------------------------------------------

    section = (
        Section.query
        .filter_by(
            section_id=section_id
        )
        .first()
    )

    if section is None:
        raise ValueError(
            "Section not found."
        )

    # --------------------------------------------------
    # Check product
    # --------------------------------------------------

    product = (
        Product.query
        .filter_by(
            product_id=product_id
        )
        .first()
    )

    if product is None:
        raise ValueError(
            "Product not found."
        )

    # --------------------------------------------------
    # Find existing stock
    # --------------------------------------------------

    stock = find_stock(
        section_id,
        product_id
    )

    # --------------------------------------------------
    # Create stock if it doesn't exist
    # --------------------------------------------------

    if stock is None:

        if movement_type == "LIQUIDATION":
            raise ValueError(
                "No stock exists for this section/product."
            )

        stock = Stock(
            section_id=section_id,
            product_id=product_id,
            quantity=0,
            updated_at=datetime.now()
        )

        create_stock(stock)

        db.session.flush()

    # --------------------------------------------------
    # Calculate new quantity
    # --------------------------------------------------

    current_quantity = float(
        stock.quantity
    )

    if movement_type == "ALIMENTATION":

        new_quantity = (
            current_quantity +
            quantity
        )

    else:

        new_quantity = (
            current_quantity -
            quantity
        )

        if new_quantity < 0:

            raise ValueError(
                "Insufficient stock."
            )

    # --------------------------------------------------
    # Update stock
    # --------------------------------------------------

    stock.quantity = new_quantity
    stock.updated_at = datetime.now()

    # --------------------------------------------------
    # Create movement history
    # --------------------------------------------------

    movement = StockMovement(

        stock_id=stock.stock_id,

        movement_type=movement_type,

        quantity=quantity,

        reason=reason,

        created_at=datetime.now(),

        created_by=user_id

    )

    create_movement(movement)

    # --------------------------------------------------
    # Commit everything together
    # --------------------------------------------------

    db.session.commit()

    return stock, movement


def initialize_stock(
    section_id,
    product_id,
    quantity,
    user_id
):

    if quantity < 0:
        raise ValueError(
            "Quantity cannot be negative."
        )

    stock = find_stock(
        section_id,
        product_id
    )

    if stock is not None:
        raise ValueError(
            "Stock already exists for this section/product."
        )

    stock = Stock(
        section_id=section_id,
        product_id=product_id,
        quantity=quantity,
        updated_at=datetime.now()
    )

    create_stock(stock)

    db.session.flush()

    if quantity > 0:

        movement = StockMovement(

            stock_id=stock.stock_id,

            movement_type="ALIMENTATION",

            quantity=quantity,

            reason="Initial stock",

            created_at=datetime.now(),

            created_by=user_id

        )

        create_movement(movement)

    db.session.commit()

    return stock
def apply_reconciliation_to_stock(operation_id, reconciliation, user_id):
    """
    Apply a successful reconciliation to stock.

    Rules:
    - reconciliation.status == "OK" -> update stock
    - reconciliation.status != "OK" -> no stock change
    - ACHAT -> subtract weighed quantity (LIQUIDATION)
    - ALIMENTATION_STOCK -> add weighed quantity (ALIMENTATION)
    - Other operation types -> no stock change

    The function does NOT commit the transaction.
    The caller/controller is responsible for commit/rollback.
    """

    from app.models.operation import Operation
    from app.models.weighing import Weighing
    from app.models.section_product import SectionProduct

    # ========================================================
    # 1. Reconciliation must be OK
    # ========================================================

    if reconciliation.status != "OK":
        return []

    # ========================================================
    # 2. Find operation
    # ========================================================

    operation = Operation.query.filter_by(
        operation_id=operation_id
    ).first()

    if operation is None:
        raise ValueError("Operation not found.")

    # ========================================================
    # 3. Only ACHAT and ALIMENTATION_STOCK affect stock
    # ========================================================

    if operation.operation_type not in [
        "ACHAT",
        "ALIMENTATION_STOCK"
    ]:
        return []

    # ========================================================
    # 4. Determine stock movement type
    # ========================================================

    if operation.operation_type == "ACHAT":
        movement_type = "LIQUIDATION"
    else:
        movement_type = "ALIMENTATION"

    # ========================================================
    # 5. Get valid weighings
    # ========================================================

    weighings = Weighing.query.filter_by(
        operation_id=operation_id,
        is_valid=1
    ).all()

    if not weighings:
        raise ValueError(
            "No valid weighing found for stock update."
        )

    results = []

    # ========================================================
    # 6. Process each weighing
    # ========================================================

    for weighing in weighings:

        section_id = int(weighing.section_id)
        quantity = float(weighing.weight)

        # Ignore invalid/zero weights
        if quantity <= 0:
            continue

        # ====================================================
        # 7. Find product configured for the section
        # ====================================================

        section_product = SectionProduct.query.filter_by(
            section_id=section_id
        ).first()

        if section_product is None:
            raise ValueError(
                f"No product configured for section {section_id}."
            )

        product_id = int(section_product.product_id)

        # ====================================================
        # 8. Find stock
        # ====================================================

        stock = find_stock(
            section_id,
            product_id
        )

        if stock is None:
            raise ValueError(
                f"No stock exists for section {section_id} "
                f"and product {product_id}."
            )

        # ====================================================
        # 9. Prevent duplicate automatic movement
        # ====================================================

        reason = (
            f"Automatic {operation.operation_type} "
            f"- Operation #{operation_id} "
            f"- Weighing #{weighing.weighing_id}"
        )

        existing_movement = StockMovement.query.filter_by(
            stock_id=stock.stock_id,
            reason=reason
        ).first()

        if existing_movement is not None:
            continue

        # ====================================================
        # 10. Current stock
        # ====================================================

        current_quantity = float(stock.quantity)

        # ====================================================
        # 11. Calculate new stock
        # ====================================================

        if movement_type == "ALIMENTATION":

            new_quantity = (
                current_quantity + quantity
            )

        else:

            new_quantity = (
                current_quantity - quantity
            )

            if new_quantity < 0:
                raise ValueError(
                    f"Insufficient stock for section {section_id} "
                    f"and product {product_id}."
                )

        # ====================================================
        # 12. Update stock
        # ====================================================

        stock.quantity = new_quantity
        stock.updated_at = datetime.now()

        # ====================================================
        # 13. Create movement
        # ====================================================

        movement = StockMovement(
            stock_id=stock.stock_id,
            movement_type=movement_type,
            quantity=quantity,
            reason=reason,
            created_at=datetime.now(),
            created_by=user_id
        )

        create_movement(movement)

        # ====================================================
        # 14. Flush NOW
        #
        # This makes Oracle/SQLAlchemy generate movement_id
        # before we put it into the response.
        # ====================================================

        db.session.flush()

        # ====================================================
        # 15. Add result
        # ====================================================

        results.append({
            "stock_id": stock.stock_id,
            "section_id": section_id,
            "product_id": product_id,
            "movement_type": movement_type,
            "quantity": quantity,
            "previous_quantity": current_quantity,
            "new_quantity": new_quantity,
            "movement_id": movement.movement_id
        })

    # ========================================================
    # IMPORTANT:
    #
    # NO db.session.commit() HERE.
    #
    # The /apply-operation endpoint will commit.
    # ========================================================

    return results